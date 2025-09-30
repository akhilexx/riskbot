"""
LLM Analyzer - Sends charts to Claude/GPT-4 Vision for analysis
"""
import base64
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List
from anthropic import Anthropic
from openai import OpenAI
from src.utils.config_loader import config
from src.utils.logger import get_logger

logger = get_logger(__name__)


class LLMAnalyzer:
    """Analyzes trading charts using LLM vision models"""
    
    def __init__(self):
        self.config = config
        self.provider = self.config.get('api_keys.llm_provider', 'anthropic')
        
        # Initialize API client
        if self.provider == 'anthropic':
            api_key = self.config.get('api_keys.anthropic_api_key')
            if not api_key or api_key.startswith('$'):
                raise ValueError("Anthropic API key not configured")
            self.client = Anthropic(api_key=api_key)
            self.model = self.config.get('analysis.model.anthropic', 'claude-3-5-sonnet-20241022')
        elif self.provider == 'openai':
            api_key = self.config.get('api_keys.openai_api_key')
            if not api_key or api_key.startswith('$'):
                raise ValueError("OpenAI API key not configured")
            self.client = OpenAI(api_key=api_key)
            self.model = self.config.get('analysis.model.openai', 'gpt-4-turbo')
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")
        
        # Load trading prompt
        self.prompt_template = self._load_prompt()
        self.results_path = Path(self.config.get('analysis.results_path', 'data/analysis'))
        self.results_path.mkdir(parents=True, exist_ok=True)
    
    def _load_prompt(self) -> str:
        """Load the trading strategy prompt"""
        prompt_file = Path('config/trading_prompt.txt')
        if not prompt_file.exists():
            raise FileNotFoundError("Trading prompt file not found")
        
        with open(prompt_file, 'r') as f:
            return f.read()
    
    def analyze_charts(self, screenshot_paths: Dict[str, str], current_positions: str = "") -> str:
        """
        Analyze charts using LLM vision
        
        Args:
            screenshot_paths: Dict mapping timeframe to file path
            current_positions: String describing current open positions
        
        Returns:
            Analysis text from LLM
        """
        logger.info(f"Starting chart analysis using {self.provider}")
        
        # Prepare prompt with current positions
        prompt = self.prompt_template.replace('{current_positions}', current_positions or "No open positions")
        
        # Analyze based on provider
        if self.provider == 'anthropic':
            analysis = self._analyze_with_claude(screenshot_paths, prompt)
        else:
            analysis = self._analyze_with_gpt4(screenshot_paths, prompt)
        
        # Save analysis
        if self.config.get('analysis.save_results', True):
            self._save_analysis(analysis)
        
        logger.info("Chart analysis completed")
        return analysis
    
    def _analyze_with_claude(self, screenshot_paths: Dict[str, str], prompt: str) -> str:
        """Analyze charts using Claude with vision"""
        # Prepare image contents
        image_contents = []
        
        for timeframe, path in sorted(screenshot_paths.items()):
            # Read and encode image
            with open(path, 'rb') as f:
                image_data = base64.standard_b64encode(f.read()).decode('utf-8')
            
            # Add image to message
            image_contents.append({
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": "image/png",
                    "data": image_data
                }
            })
            
            # Add label for timeframe
            image_contents.append({
                "type": "text",
                "text": f"\n[{timeframe.upper()} Timeframe Chart]\n"
            })
        
        # Add the main prompt
        image_contents.append({
            "type": "text",
            "text": prompt
        })
        
        # Call Claude API
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=self.config.get('analysis.max_tokens', 4096),
                temperature=self.config.get('analysis.temperature', 0.3),
                messages=[{
                    "role": "user",
                    "content": image_contents
                }]
            )
            
            return response.content[0].text
            
        except Exception as e:
            logger.error(f"Claude API error: {e}")
            raise
    
    def _analyze_with_gpt4(self, screenshot_paths: Dict[str, str], prompt: str) -> str:
        """Analyze charts using GPT-4 Vision"""
        # Prepare image contents
        image_contents = []
        
        for timeframe, path in sorted(screenshot_paths.items()):
            # Read and encode image
            with open(path, 'rb') as f:
                image_data = base64.standard_b64encode(f.read()).decode('utf-8')
            
            # Add image
            image_contents.append({
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/png;base64,{image_data}",
                    "detail": "high"
                }
            })
            
            # Add label
            image_contents.append({
                "type": "text",
                "text": f"[{timeframe.upper()} Timeframe Chart]"
            })
        
        # Add main prompt
        image_contents.append({
            "type": "text",
            "text": prompt
        })
        
        # Call GPT-4 API
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                max_tokens=self.config.get('analysis.max_tokens', 4096),
                temperature=self.config.get('analysis.temperature', 0.3),
                messages=[{
                    "role": "user",
                    "content": image_contents
                }]
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"GPT-4 API error: {e}")
            raise
    
    def _save_analysis(self, analysis: str):
        """Save analysis to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"analysis_{timestamp}.txt"
        filepath = self.results_path / filename
        
        with open(filepath, 'w') as f:
            f.write(f"Analysis generated: {datetime.now().isoformat()}\n")
            f.write("="*80 + "\n\n")
            f.write(analysis)
        
        logger.debug(f"Saved analysis to {filepath}")
    
    def cleanup_old_analyses(self, days: int = None):
        """Delete analyses older than specified days"""
        if days is None:
            days = self.config.get('advanced.keep_analysis_days', 90)
        
        import time
        cutoff_time = time.time() - (days * 86400)
        deleted = 0
        
        for filepath in self.results_path.glob('*.txt'):
            if filepath.stat().st_mtime < cutoff_time:
                filepath.unlink()
                deleted += 1
        
        if deleted > 0:
            logger.info(f"Cleaned up {deleted} old analyses") 