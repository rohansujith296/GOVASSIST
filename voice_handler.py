import speech_recognition as sr
from gtts import gTTS
import tempfile
import os
import logging

logger = logging.getLogger(__name__)

class VoiceHandler:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = 4000
        self.recognizer.dynamic_energy_threshold = True
        
    def speech_to_text(self, audio_file=None):
        """Convert speech to text"""
        try:
            if audio_file:
                with sr.AudioFile(audio_file) as source:
                    audio = self.recognizer.record(source)
            else:
                with sr.Microphone() as source:
                    logger.info("Listening... Please speak now.")
                    self.recognizer.adjust_for_ambient_noise(source, duration=1)
                    audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
            
            text = self.recognizer.recognize_google(audio)
            logger.info(f"Recognized text: {text}")
            return {'success': True, 'text': text}
            
        except sr.UnknownValueError:
            logger.error("Could not understand audio")
            return {'success': False, 'error': 'Could not understand audio. Please try again.'}
        
        except sr.RequestError as e:
            logger.error(f"Speech recognition error: {e}")
            return {'success': False, 'error': 'Speech recognition service error.'}
        
        except Exception as e:
            logger.error(f"Error in speech to text: {e}")
            return {'success': False, 'error': str(e)}
    
    def text_to_speech(self, text, lang='en', slow=False):
        """Convert text to speech and return audio file path"""
        try:
            tts = gTTS(text=text, lang=lang, slow=slow)
            
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
            temp_file.close()
            
            tts.save(temp_file.name)
            logger.info(f"Audio saved to {temp_file.name}")
            
            return {'success': True, 'audio_path': temp_file.name}
            
        except Exception as e:
            logger.error(f"Error in text to speech: {e}")
            return {'success': False, 'error': str(e)}
    
    def cleanup_audio_file(self, file_path):
        """Clean up temporary audio files"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Cleaned up audio file: {file_path}")
        except Exception as e:
            logger.error(f"Error cleaning up audio file: {e}")
    
    def process_voice_query(self, audio_input=None):
        """Process voice query and return text"""
        result = self.speech_to_text(audio_input)
        
        if result['success']:
            return result['text']
        else:
            raise Exception(result['error'])
    
    def generate_voice_response(self, text):
        """Generate voice response from text"""
        result = self.text_to_speech(text)
        
        if result['success']:
            return result['audio_path']
        else:
            raise Exception(result['error'])
    
    def get_supported_languages(self):
        """Get list of supported languages for TTS"""
        return {
            'en': 'English',
            'es': 'Spanish',
            'fr': 'French',
            'de': 'German',
            'it': 'Italian',
            'pt': 'Portuguese',
            'ru': 'Russian',
            'ja': 'Japanese',
            'ko': 'Korean',
            'zh-cn': 'Chinese (Simplified)',
            'hi': 'Hindi',
            'ar': 'Arabic'
        }