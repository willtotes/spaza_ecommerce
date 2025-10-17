from django.core.management.base import BaseCommand
from services.email_service import EmailService
from django.conf import settings

class Command(BaseCommand):
    help = 'Test Django email functionality'
    
    def add_arguments(self, parser):
        parser.add_argument('--email', type=str, help='Email address to send test to')
    
    def handle(self, *args, **options):
        test_email = options.get('email', 'tsotetsi.will@gmail.com')
        
        self.stdout.write("🔧 Testing Django Email Configuration...")
        
        self.stdout.write(f"EMAIL_HOST: {settings.EMAIL_HOST}")
        self.stdout.write(f"EMAIL_PORT: {settings.EMAIL_PORT}")
        self.stdout.write(f"EMAIL_USE_TLS: {settings.EMAIL_USE_TLS}")
        self.stdout.write(f"EMAIL_HOST_USER: {settings.EMAIL_HOST_USER}")
        self.stdout.write(f"DEFAULT_FROM_EMAIL: {settings.DEFAULT_FROM_EMAIL}")
        self.stdout.write(f"EMAIL_BACKEND: {settings.EMAIL_BACKEND}")
        
        self.stdout.write(f"\nSending test email to {test_email}...")
        success = EmailService.send_test_email(test_email)
        
        if success:
            self.stdout.write(
                self.style.SUCCESS('Test email sent successfully!')
            )
            if settings.DEBUG and settings.EMAIL_BACKEND == 'django.core.mail.backends.console.EmailBackend':
                self.stdout.write(
                    self.style.WARNING('Check your console for the email output (using console backend)')
                )
            else:
                self.stdout.write('Check your email inbox and spam folder')
        else:
            self.stdout.write(
                self.style.ERROR('Failed to send test email. Check your email configuration.')
            )