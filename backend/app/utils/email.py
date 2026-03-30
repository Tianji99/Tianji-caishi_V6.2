# backend/app/utils/email.py
# V7 FASE 9 — Email Service for password reset and notifications

import logging
import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, List, Optional
from ..config import settings

logger = logging.getLogger(__name__)

class EmailService:
    """Email service for sending password reset and notification emails."""
    
    def __init__(self):
        self.smtp_host = os.getenv("SMTP_HOST", "")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = os.getenv("SMTP_USER", "")
        self.smtp_password = os.getenv("SMTP_PASSWORD", "")
        self.from_email = os.getenv("SMTP_FROM_EMAIL", "noreply@tianjicaishi.com")
        self.enabled = bool(self.smtp_host and self.smtp_user and self.smtp_password)
        
        if not self.enabled:
            logger.warning("SMTP not configured. Email service running in debug mode.")
    
    def send_password_reset_email(self, to_email: str, reset_token: str, user_name: str = "") -> bool:
        """Send password reset email with reset link."""
        reset_url = f"{settings.FRONTEND_URL or 'https://tianjicaishi.com'}/reset-password?token={reset_token}"
        
        subject = "Reset Password - TianJi CaiShi"
        body = f"""
        Halo {user_name or 'User'},

        Anda telah meminta untuk mereset password akun TianJi CaiShi Anda.

        Klik link berikut untuk reset password Anda:
        {reset_url}

        Link ini akan kedaluwarsa dalam 1 jam.

        Jika Anda tidak meminta reset password, abaikan email ini.

        Salam,
        Tim TianJi CaiShi
        """
        
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>Reset Password - TianJi CaiShi</title>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(90deg, #0A2A1E, #1A0A35); color: white; padding: 20px; text-align: center; border-radius: 10px 10px 0 0; }}
                .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; border: 1px solid #ddd; }}
                .button {{ display: inline-block; background: linear-gradient(90deg, #10B981, #7C3AED); color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; font-weight: bold; margin: 15px 0; }}
                .footer {{ margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd; color: #666; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🧬 TianJi CaiShi</h1>
                    <p>Metafisika Trading Intelligence</p>
                </div>
                <div class="content">
                    <h2>Reset Password</h2>
                    <p>Halo <strong>{user_name or 'User'}</strong>,</p>
                    <p>Anda telah meminta untuk mereset password akun TianJi CaiShi Anda.</p>
                    
                    <p>
                        <a href="{reset_url}" class="button">Reset Password</a>
                    </p>
                    
                    <p>Atau copy link berikut:</p>
                    <p style="word-break: break-all; background: #eee; padding: 10px; border-radius: 4px;">
                        {reset_url}
                    </p>
                    
                    <p><strong>Link ini akan kedaluwarsa dalam 1 jam.</strong></p>
                    
                    <p>Jika Anda tidak meminta reset password, abaikan email ini.</p>
                </div>
                <div class="footer">
                    <p>&copy; 2026 TianJi CaiShi. All rights reserved.</p>
                    <p>This is an automated email, please do not reply.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return self._send_email(to_email, subject, body, html_body)
    
    def send_welcome_email(self, to_email: str, user_name: str) -> bool:
        """Send welcome email to new user."""
        subject = "Selamat Datang di TianJi CaiShi!"
        body = f"""
        Halo {user_name},

        Selamat bergabung dengan TianJi CaiShi — sistem trading intelligence berbasis metafisika.

        Akun Anda telah berhasil dibuat. Anda dapat login menggunakan email ini.

        Fitur yang tersedia:
        - Oracle View: Analisis energi kosmik harian
        - Market Intelligence: Data pasar real-time dengan scoring metafisika
        - Timing Intelligence: Waktu terbaik untuk entry/exit
        - DNA Profile: Profil metafisika pribadi Anda
        - Analytics: Analisis performa dan risk management

        Jika Anda memiliki pertanyaan, jangan ragu untuk menghubungi kami.

        Salam,
        Tim TianJi CaiShi
        """
        
        html_body = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <title>Selamat Datang di TianJi CaiShi</title>
        </head>
        <body>
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                <div style="background: linear-gradient(90deg, #0A2A1E, #1A0A35); color: white; padding: 20px; text-align: center; border-radius: 10px 10px 0 0;">
                    <h1>🧬 TianJi CaiShi</h1>
                    <p>Metafisika Trading Intelligence</p>
                </div>
                <div style="background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; border: 1px solid #ddd;">
                    <h2>Selamat Datang, {user_name}!</h2>
                    <p>Akun TianJi CaiShi Anda telah berhasil dibuat.</p>
                    
                    <div style="background: white; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #10B981;">
                        <h3>Fitur yang tersedia:</h3>
                        <ul>
                            <li><strong>🔮 Oracle View</strong> — Analisis energi kosmik harian</li>
                            <li><strong>📈 Market Intelligence</strong> — Data pasar real-time dengan scoring metafisika</li>
                            <li><strong>⏰ Timing Intelligence</strong> — Waktu terbaik untuk entry/exit</li>
                            <li><strong>🧬 DNA Profile</strong> — Profil metafisika pribadi Anda</li>
                            <li><strong>📊 Analytics</strong> — Analisis performa dan risk management</li>
                        </ul>
                    </div>
                    
                    <p>Login sekarang untuk mulai menjelajahi platform kami.</p>
                    
                    <div style="text-align: center; margin: 30px 0;">
                        <a href="{settings.FRONTEND_URL or 'https://tianjicaishi.com'}/login" style="display: inline-block; background: linear-gradient(90deg, #10B981, #7C3AED); color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; font-weight: bold;">
                            Login ke Akun Anda
                        </a>
                    </div>
                </div>
                <div style="margin-top: 30px; padding-top: 20px; border-top: 1px solid #ddd; color: #666; font-size: 12px; text-align: center;">
                    <p>&copy; 2026 TianJi CaiShi. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return self._send_email(to_email, subject, body, html_body)
    
    def _send_email(self, to_email: str, subject: str, text_body: str, html_body: str = None) -> bool:
        """Send email using SMTP or log in debug mode."""
        if not self.enabled:
            # Debug mode: log to console
            logger.info(f"DEBUG EMAIL - To: {to_email}, Subject: {subject}")
            logger.info(f"Body:\n{text_body}")
            if html_body:
                logger.info(f"HTML Body (truncated): {html_body[:200]}...")
            return True
        
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.from_email
            msg['To'] = to_email
            
            # Attach body parts
            msg.attach(MIMEText(text_body, 'plain'))
            if html_body:
                msg.attach(MIMEText(html_body, 'html'))
            
            # Send email
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            
            logger.info(f"Email sent successfully to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {e}")
            return False

# Global email service instance
email_service = EmailService()