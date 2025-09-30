"""
Position Monitor - Tracks open trades and generates alerts
"""
import time
from typing import List, Dict, Optional
from datetime import datetime
import MetaTrader5 as mt5
from src.utils.config_loader import config
from src.utils.logger import get_logger

logger = get_logger(__name__)


class Position:
    """Represents a trading position"""
    def __init__(self, data: dict):
        self.ticket = data.get('ticket')
        self.symbol = data.get('symbol')
        self.type = data.get('type')  # 0=buy, 1=sell
        self.volume = data.get('volume')
        self.open_price = data.get('price_open')
        self.current_price = data.get('price_current')
        self.sl = data.get('sl')
        self.tp = data.get('tp')
        self.profit = data.get('profit')
        self.comment = data.get('comment', '')
        self.open_time = data.get('time')
    
    def to_dict(self) -> dict:
        return {
            'ticket': self.ticket,
            'symbol': self.symbol,
            'type': 'BUY' if self.type == 0 else 'SELL',
            'volume': self.volume,
            'open_price': self.open_price,
            'current_price': self.current_price,
            'sl': self.sl,
            'tp': self.tp,
            'profit': self.profit,
            'comment': self.comment
        }
    
    def get_pips_to_sl(self) -> Optional[float]:
        """Calculate pips to stop loss"""
        if not self.sl:
            return None
        
        if self.type == 0:  # Buy
            pips = (self.current_price - self.sl) * 10000
        else:  # Sell
            pips = (self.sl - self.current_price) * 10000
        
        return round(pips, 1)
    
    def get_pips_to_tp(self) -> Optional[float]:
        """Calculate pips to take profit"""
        if not self.tp:
            return None
        
        if self.type == 0:  # Buy
            pips = (self.tp - self.current_price) * 10000
        else:  # Sell
            pips = (self.current_price - self.tp) * 10000
        
        return round(pips, 1)


class PositionMonitor:
    """Monitors trading positions and generates alerts"""
    
    def __init__(self):
        self.config = config
        self.broker = self.config.get('trading.broker', 'mt5')
        self.symbol = self.config.get('trading.symbol', 'XAUUSD')
        self.check_interval = self.config.get('monitoring.check_interval', 15) * 60  # Convert to seconds
        self.last_alerts = {}  # Track last alert time per position
        
        # Initialize broker connection
        if self.broker == 'mt5':
            self._init_mt5()
    
    def _init_mt5(self):
        """Initialize MT5 connection"""
        if not mt5.initialize():
            logger.error(f"MT5 initialization failed: {mt5.last_error()}")
            return
        
        # Login
        login = self.config.get('trading.mt5_login')
        password = self.config.get('trading.mt5_password')
        server = self.config.get('trading.mt5_server')
        
        if login and not str(login).startswith('$'):
            if mt5.login(int(login), password, server):
                logger.info(f"Connected to MT5 account {login}")
            else:
                logger.error(f"MT5 login failed: {mt5.last_error()}")
        else:
            logger.warning("MT5 credentials not configured")
    
    def get_open_positions(self) -> List[Position]:
        """Get all open positions"""
        if self.broker == 'mt5':
            return self._get_mt5_positions()
        else:
            logger.warning(f"Broker {self.broker} not supported for position monitoring")
            return []
    
    def _get_mt5_positions(self) -> List[Position]:
        """Get positions from MT5"""
        positions = []
        
        # Get positions for symbol
        mt5_positions = mt5.positions_get(symbol=self.symbol)
        
        if mt5_positions is None:
            logger.debug("No open positions")
            return []
        
        for pos in mt5_positions:
            position_data = {
                'ticket': pos.ticket,
                'symbol': pos.symbol,
                'type': pos.type,
                'volume': pos.volume,
                'price_open': pos.price_open,
                'price_current': pos.price_current,
                'sl': pos.sl,
                'tp': pos.tp,
                'profit': pos.profit,
                'comment': pos.comment,
                'time': pos.time
            }
            positions.append(Position(position_data))
        
        return positions
    
    def check_alerts(self, positions: List[Position]) -> List[Dict]:
        """
        Check positions for alert conditions
        Returns list of alerts
        """
        alerts = []
        alert_config = self.config.get('monitoring.alerts', {})
        
        for pos in positions:
            # Check stop loss proximity
            sl_warning_pips = alert_config.get('stop_loss_warning_pips', 10)
            pips_to_sl = pos.get_pips_to_sl()
            
            if pips_to_sl is not None and 0 < pips_to_sl <= sl_warning_pips:
                if not self._recently_alerted(pos.ticket, 'sl_warning'):
                    alerts.append({
                        'type': 'sl_warning',
                        'position': pos,
                        'message': f"⚠️ Stop Loss Warning: {pips_to_sl:.1f} pips away",
                        'severity': 'high'
                    })
                    self._mark_alerted(pos.ticket, 'sl_warning')
            
            # Check take profit proximity
            tp_warning_pips = alert_config.get('take_profit_warning_pips', 10)
            pips_to_tp = pos.get_pips_to_tp()
            
            if pips_to_tp is not None and 0 < pips_to_tp <= tp_warning_pips:
                if not self._recently_alerted(pos.ticket, 'tp_warning'):
                    alerts.append({
                        'type': 'tp_warning',
                        'position': pos,
                        'message': f"🎯 Take Profit Close: {pips_to_tp:.1f} pips away",
                        'severity': 'medium'
                    })
                    self._mark_alerted(pos.ticket, 'tp_warning')
            
            # Check profit milestones
            profit_levels = alert_config.get('profit_alert_levels', [])
            for level in profit_levels:
                if pos.profit >= level:
                    if not self._recently_alerted(pos.ticket, f'profit_{level}'):
                        alerts.append({
                            'type': 'profit_milestone',
                            'position': pos,
                            'message': f"💰 Profit Milestone: ${pos.profit:.2f} (Target: ${level})",
                            'severity': 'medium'
                        })
                        self._mark_alerted(pos.ticket, f'profit_{level}')
                    break
            
            # Check loss milestones
            loss_levels = alert_config.get('loss_alert_levels', [])
            for level in loss_levels:
                if pos.profit <= -level:
                    if not self._recently_alerted(pos.ticket, f'loss_{level}'):
                        alerts.append({
                            'type': 'loss_milestone',
                            'position': pos,
                            'message': f"📉 Loss Alert: ${pos.profit:.2f}",
                            'severity': 'high'
                        })
                        self._mark_alerted(pos.ticket, f'loss_{level}')
                    break
        
        return alerts
    
    def _recently_alerted(self, ticket: int, alert_type: str, cooldown: int = 3600) -> bool:
        """Check if we recently sent this alert (default 1 hour cooldown)"""
        key = f"{ticket}_{alert_type}"
        if key in self.last_alerts:
            elapsed = time.time() - self.last_alerts[key]
            return elapsed < cooldown
        return False
    
    def _mark_alerted(self, ticket: int, alert_type: str):
        """Mark that we sent an alert"""
        key = f"{ticket}_{alert_type}"
        self.last_alerts[key] = time.time()
    
    def format_positions_summary(self, positions: List[Position]) -> str:
        """Format positions for display"""
        if not positions:
            return "No open positions"
        
        summary = []
        for pos in positions:
            type_str = "BUY" if pos.type == 0 else "SELL"
            pips_to_sl = pos.get_pips_to_sl()
            pips_to_tp = pos.get_pips_to_tp()
            
            summary.append(
                f"Ticket #{pos.ticket}: {type_str} {pos.volume} lots {pos.symbol}\n"
                f"  Entry: {pos.open_price:.5f} | Current: {pos.current_price:.5f}\n"
                f"  P&L: ${pos.profit:.2f}\n"
                f"  SL: {pos.sl:.5f} ({pips_to_sl:.1f} pips) | TP: {pos.tp:.5f} ({pips_to_tp:.1f} pips)"
            )
        
        return "\n\n".join(summary)
    
    def shutdown(self):
        """Cleanup and shutdown"""
        if self.broker == 'mt5':
            mt5.shutdown()
            logger.info("MT5 connection closed") 