"""Garmin Connect authentication module with secure credential handling."""

import os
import logging
import getpass
from typing import Optional, Tuple
from garminconnect import Garmin, GarminConnectConnectionError

# Fix garth issue creating garmin login failure
import garth.http
garth.http.USER_AGENT = {"User-Agent": "GCM-iOS-5.7.2.1"}


class GarminAuthenticator:
    """Handles authentication to Garmin Connect with secure credential management."""
    
    def __init__(self, email: Optional[str] = None, password: Optional[str] = None):
        """
        Initialize authenticator with optional credentials.
        
        Args:
            email: Garmin Connect email (optional, will prompt if not provided)
            password: Garmin Connect password (optional, will prompt if not provided)
        """
        self.email = email
        self.password = password
        self.service: Optional[Garmin] = None
        self._setup_logging()
        
    def _setup_logging(self):
        """Set up logging for authentication events."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
    
    def _get_credentials_from_env(self) -> Tuple[Optional[str], Optional[str]]:
        """Get credentials from environment variables."""
        email = os.getenv('GARMIN_EMAIL')
        password = os.getenv('GARMIN_PASSWORD')
        
        if email and password:
            self.logger.info("Using credentials from environment variables")
            return email, password
        elif email:
            self.logger.info("Email found in environment, password will be prompted")
            return email, None
        else:
            self.logger.info("No credentials found in environment variables")
            return None, None
    
    def _prompt_for_credentials(self) -> Tuple[str, str]:
        """Interactively prompt user for credentials."""
        print("\nGarmin Connect Authentication Required")
        print("Tip: Set GARMIN_EMAIL and GARMIN_PASSWORD environment variables to avoid prompts")
        print("-" * 60)
        
        if not self.email:
            self.email = input("Garmin Connect Email: ").strip()
            
        if not self.password:
            self.password = getpass.getpass("Garmin Connect Password: ")
            
        return self.email, self.password
    
    def _get_credentials(self) -> Tuple[str, str]:
        """Get credentials using fallback chain: provided -> env vars -> prompt."""
        
        # Use provided credentials if available
        if self.email and self.password:
            self.logger.info("Using provided credentials")
            return self.email, self.password
            
        # Try environment variables
        env_email, env_password = self._get_credentials_from_env()
        if env_email and env_password:
            return env_email, env_password
        elif env_email:
            self.email = env_email
            
        # Fall back to interactive prompt
        return self._prompt_for_credentials()
    
    def authenticate(self) -> Garmin:
        """
        Authenticate with Garmin Connect and return service instance.
        
        Returns:
            Garmin service instance for making API calls
            
        Raises:
            GarminConnectConnectionError: If authentication fails
            Exception: For other authentication errors
        """
        msg_intro = f'\n\nauthenticate() - Connecting to Garmin Connect\n'
        print(msg_intro)
        self.logger.info(msg_intro)
        
        try:
            # Get credentials
            email, password = self._get_credentials()
            
            # Create Garmin service instance
            self.service = Garmin(email=email, password=password)
            
            # Attempt login
            self.service.login()
            
            msg_success = f'\n\nSuccessfully authenticated to Garmin Connect\n'
            print(msg_success)
            self.logger.info(msg_success)
            
            return self.service
            
        except GarminConnectConnectionError as e:
            msg_error = (f'\n\nConnection error occurred while trying to connect to Garmin Connect!\n'
                        f'Error details: {e}\n'
                        f'Please check your internet connection and try again.\n')
            print(msg_error)
            self.logger.error(msg_error)
            raise
            
        except Exception as e:
            msg_error = (f'\n\nAuthentication to Garmin Connect failed:\n'
                        f'{e}\n'
                        f'Please check your credentials and try again.\n')
            print(msg_error)
            self.logger.error(msg_error)
            raise
    
    def get_service(self) -> Optional[Garmin]:
        """
        Get the authenticated Garmin service instance.
        
        Returns:
            Garmin service instance if authenticated, None otherwise
        """
        return self.service
    
    def is_authenticated(self) -> bool:
        """
        Check if currently authenticated to Garmin Connect.
        
        Returns:
            True if authenticated, False otherwise
        """
        return self.service is not None
    
    def reconnect(self) -> Garmin:
        """
        Reconnect to Garmin Connect (useful for session expiry).
        
        Returns:
            Garmin service instance
            
        Raises:
            GarminConnectConnectionError: If reconnection fails
        """
        self.logger.info("Attempting to reconnect to Garmin Connect")
        self.service = None  # Clear existing session
        return self.authenticate()


def create_authenticator(email: Optional[str] = None, password: Optional[str] = None) -> GarminAuthenticator:
    """
    Factory function to create and authenticate a Garmin authenticator.
    
    Args:
        email: Optional email (will use env vars or prompt if not provided)
        password: Optional password (will use env vars or prompt if not provided)
        
    Returns:
        Authenticated GarminAuthenticator instance
        
    Raises:
        GarminConnectConnectionError: If authentication fails
    """
    authenticator = GarminAuthenticator(email, password)
    authenticator.authenticate()
    return authenticator


def get_authenticated_service(email: Optional[str] = None, password: Optional[str] = None) -> Garmin:
    """
    Convenience function to get an authenticated Garmin service instance.
    
    Args:
        email: Optional email (will use env vars or prompt if not provided)  
        password: Optional password (will use env vars or prompt if not provided)
        
    Returns:
        Authenticated Garmin service instance
        
    Raises:
        GarminConnectConnectionError: If authentication fails
    """
    authenticator = create_authenticator(email, password)
    return authenticator.get_service()