from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

class EmailService:
    @staticmethod
    def send_order_confirmation(order, customer_email):
        """
        Send order confirmation email using Django's email system
        """
        try:
            context = {
                'order': order,
                'customer_email': customer_email,
                'order_items': order.items.all(),
            }
            html_content = render_to_string('emails/order_confirmation.html', context)
            text_content = strip_tags(html_content)
            subject = f'Order Confirmation #{order.id} - Spaza E-Commerce'
            from_email = settings.DEFAULT_FROM_EMAIL
            to_email = [customer_email]
            
            email = EmailMultiAlternatives(
                subject=subject,
                body=text_content,
                from_email=from_email,
                to=to_email,
            )
            email.attach_alternative(html_content, "text/html")
            email.send(fail_silently=False)
            logger.info(f"Order confirmation email sent to {customer_email}")
            return True
        except Exception as e:
            logger.error(f"Failed to send order confirmation email: {e}")
            return False
    
    @staticmethod
    def send_seller_notification(order):

        try:
            seller_notifications = {}
            for item in order.items.all():
                if item.product.source == 'seller' and item.product.seller:
                    seller_email = item.product.seller.email
                    if seller_email not in seller_notifications:
                        seller_notifications[seller_email] = []
                    seller_notifications[seller_email].append(item)

            for seller_email, items in seller_notifications.items():
                context = {
                    'order': order,
                    'seller_email': seller_email,
                    'items': items,
                    'total_seller_amount': sum(item.total_price for item in items),
                }
                html_content = render_to_string('emails/seller_notification.html', context)
                text_content = strip_tags(html_content)
                subject = f'New Order #{order.id} - Your Products'
                from_email = settings.DEFAULT_FROM_EMAIL
                
                email = EmailMultiAlternatives(
                    subject=subject,
                    body=text_content,
                    from_email=from_email,
                    to=[seller_email],
                )
                email.attach_alternative(html_content, "text/html")
                email.send(fail_silently=True)
                
                logger.info(f"Seller notification sent to {seller_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send seller notifications: {e}")
            return False
    
    @staticmethod
    def send_test_email(to_email):
        try:
            subject = 'Test Email - Spaza E-Commerce'
            message = """
            Hello!
            
            This is a test email from your Spaza E-Commerce.
            
            If you're receiving this, your email configuration is working correctly!
            
            Best regards,
            Spaza E-Commerce Team
            """
            
            from_email = settings.DEFAULT_FROM_EMAIL
            
            email = EmailMultiAlternatives(
                subject = subject,
                body = message,
                from_email = from_email,
                to = [to_email],
            )
            email.send(fail_silently=False)
            logger.info(f"Test email sent to {to_email}")
            return True    
        except Exception as e:
            logger.error(f"Failed to send test email: {e}")
            return False