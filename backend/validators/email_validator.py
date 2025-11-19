"""
Email Domain Validator
Blocks temporary, disposable, and non-official email domains
"""
import re
from typing import Dict, Any, List, Set


class EmailDomainValidator:
    """Validator for email domains"""
    
    # نطاقات محظورة (مؤقتة وغير رسمية)
    BLOCKED_DOMAINS = {
        # نطاقات عراقية غير رسمية
        'iq',
        
        # نطاقات مؤقتة شائعة
        '10minutemail.com',
        'guerrillamail.com',
        'mailinator.com',
        'tempmail.com',
        'throwaway.email',
        'temp-mail.org',
        'maildrop.cc',
        'yopmail.com',
        'fakeinbox.com',
        'trashmail.com',
        'getnada.com',
        'emailondeck.com',
        'mohmal.com',
        'sharklasers.com',
        'guerrillamail.info',
        'grr.la',
        'guerrillamail.biz',
        'guerrillamail.de',
        'spam4.me',
        'mailnesia.com',
        'mytemp.email',
        'temp-mail.io',
        'tempmail.net',
        'dispostable.com',
        'mintemail.com',
        'mailcatch.com',
        'emailtemporario.com.br',
        'tempr.email',
        'getairmail.com',
        'throwawaymail.com',
        'mt2015.com',
        'mt2014.com',
        'thankyou2010.com',
        'trash-mail.com',
        'jetable.org',
        'spamgourmet.com',
        'incognitomail.com',
        'anonymbox.com',
        'bugmenot.com',
        'deadaddress.com',
        'despam.it',
        'disposeamail.com',
        'dodgeit.com',
        'dontreg.com',
        'emailias.com',
        'emz.net',
        'filzmail.com',
        'haltospam.com',
        'hidemail.de',
        'imails.info',
        'inboxalias.com',
        'jetable.net',
        'kasmail.com',
        'link2mail.net',
        'litedrop.com',
        'lroid.com',
        'mailbidon.com',
        'mailexpire.com',
        'mailforspam.com',
        'mailfreeonline.com',
        'mailin8r.com',
        'mailmetrash.com',
        'mailmoat.com',
        'mailnull.com',
        'mailshell.com',
        'mailsiphon.com',
        'mailslite.com',
        'mailzilla.com',
        'mbx.cc',
        'mega.zik.dj',
        'meltmail.com',
        'mierdamail.com',
        'mintemail.com',
        'mytrashmail.com',
        'nobulk.com',
        'no-spam.ws',
        'nospam.ze.tc',
        'nospamfor.us',
        'nowmymail.com',
        'objectmail.com',
        'obobbo.com',
        'oneoffemail.com',
        'onewaymail.com',
        'pookmail.com',
        'proxymail.eu',
        'put2.net',
        'quickinbox.com',
        'rcpt.at',
        'recode.me',
        'recursor.net',
        'regbypass.com',
        'rmqkr.net',
        'safe-mail.net',
        'selfdestructingmail.com',
        'sendspamhere.com',
        'shiftmail.com',
        'skeefmail.com',
        'slaskpost.se',
        'slopsbox.com',
        'smellfear.com',
        'snakemail.com',
        'sneakemail.com',
        'sogetthis.com',
        'soodonims.com',
        'spam.la',
        'spamavert.com',
        'spambob.net',
        'spambog.com',
        'spambog.de',
        'spambog.ru',
        'spambox.us',
        'spamcannon.com',
        'spamcannon.net',
        'spamcon.org',
        'spamcorptastic.com',
        'spamcowboy.com',
        'spamcowboy.net',
        'spamcowboy.org',
        'spamday.com',
        'spamex.com',
        'spamfree24.com',
        'spamfree24.de',
        'spamfree24.eu',
        'spamfree24.info',
        'spamfree24.net',
        'spamfree24.org',
        'spamgourmet.com',
        'spamgourmet.net',
        'spamgourmet.org',
        'spamherelots.com',
        'spamhereplease.com',
        'spamhole.com',
        'spamify.com',
        'spaminator.de',
        'spamkill.info',
        'spaml.com',
        'spaml.de',
        'spammotel.com',
        'spamobox.com',
        'spamoff.de',
        'spamslicer.com',
        'spamspot.com',
        'spamthis.co.uk',
        'spamthisplease.com',
        'spamtrail.com',
        'speed.1s.fr',
        'supergreatmail.com',
        'supermailer.jp',
        'suremail.info',
        'teewars.org',
        'teleworm.com',
        'teleworm.us',
        'tempalias.com',
        'tempemail.biz',
        'tempemail.com',
        'tempe-mail.com',
        'tempinbox.co.uk',
        'tempinbox.com',
        'tempmail.eu',
        'tempmaildemo.com',
        'tempmailer.com',
        'tempmailer.de',
        'tempomail.fr',
        'temporarily.de',
        'temporarioemail.com.br',
        'temporaryemail.net',
        'temporaryforwarding.com',
        'temporaryinbox.com',
        'temporarymailaddress.com',
        'tempthe.net',
        'thankyou2010.com',
        'thisisnotmyrealemail.com',
        'throwawayemailaddress.com',
        'tilien.com',
        'tmailinator.com',
        'tradermail.info',
        'trash2009.com',
        'trashemail.de',
        'trashmail.at',
        'trashmail.com',
        'trashmail.de',
        'trashmail.me',
        'trashmail.net',
        'trashmail.org',
        'trashmail.ws',
        'trashymail.com',
        'trashymail.net',
        'trillianpro.com',
        'twinmail.de',
        'tyldd.com',
        'uggsrock.com',
        'upliftnow.com',
        'uplipht.com',
        'venompen.com',
        'veryrealemail.com',
        'viditag.com',
        'viewcastmedia.com',
        'viewcastmedia.net',
        'viewcastmedia.org',
        'webm4il.info',
        'wegwerfadresse.de',
        'wegwerfemail.de',
        'wegwerfmail.de',
        'wegwerfmail.net',
        'wegwerfmail.org',
        'wetrainbayarea.com',
        'wetrainbayarea.org',
        'wh4f.org',
        'whyspam.me',
        'willselfdestruct.com',
        'winemaven.info',
        'wronghead.com',
        'wuzup.net',
        'wuzupmail.net',
        'www.e4ward.com',
        'www.mailinator.com',
        'wwwnew.eu',
        'xagloo.com',
        'xemaps.com',
        'xents.com',
        'xmaily.com',
        'xoxy.net',
        'yapped.net',
        'yopmail.com',
        'yopmail.fr',
        'yopmail.net',
        'yourdomain.com',
        'yuurok.com',
        'zehnminuten.de',
        'zehnminutenmail.de',
        'zippymail.info',
        'zoemail.net',
        'zomg.info',
    }
    
    # امتدادات نطاقات محظورة
    BLOCKED_TLDS = {
        'iq',  # العراق - غير رسمي
        'x',   # نطاق X (تويتر سابقاً)
    }
    
    # نطاقات مسموحة (رسمية وموثوقة)
    ALLOWED_DOMAINS = {
        # نطاقات عالمية رئيسية
        'gmail.com',
        'yahoo.com',
        'outlook.com',
        'hotmail.com',
        'live.com',
        'msn.com',
        'icloud.com',
        'me.com',
        'mac.com',
        'aol.com',
        'protonmail.com',
        'proton.me',
        'zoho.com',
        'mail.com',
        'gmx.com',
        'yandex.com',
        'mail.ru',
        
        # نطاقات تعليمية
        'edu',
        'ac.uk',
        'edu.sa',
        'edu.eg',
        
        # نطاقات حكومية
        'gov',
        'gov.sa',
        'gov.ae',
        'gov.eg',
        
        # نطاقات شركات كبرى
        'apple.com',
        'microsoft.com',
        'google.com',
        'amazon.com',
        'ibm.com',
        'oracle.com',
        'salesforce.com',
        
        # نطاقات عربية رسمية
        'maktoob.com',
        'arabia.com',
    }
    
    # نمط البريد الإلكتروني
    EMAIL_PATTERN = re.compile(
        r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    )
    
    @classmethod
    def validate_email(cls, email: str) -> Dict[str, Any]:
        """
        Validate email address
        
        Args:
            email: Email address to validate
            
        Returns:
            Dictionary with validation result
        """
        # تحويل إلى lowercase
        email = email.lower().strip()
        
        # التحقق من الصيغة الأساسية
        if not cls.EMAIL_PATTERN.match(email):
            return {
                'valid': False,
                'reason': 'invalid_format',
                'message': 'صيغة البريد الإلكتروني غير صحيحة',
                'message_en': 'Invalid email format'
            }
        
        # استخراج النطاق
        try:
            domain = email.split('@')[1]
        except IndexError:
            return {
                'valid': False,
                'reason': 'invalid_format',
                'message': 'صيغة البريد الإلكتروني غير صحيحة',
                'message_en': 'Invalid email format'
            }
        
        # استخراج الامتداد (TLD)
        try:
            tld = domain.split('.')[-1]
        except IndexError:
            tld = ''
        
        # التحقق من النطاقات المحظورة
        if domain in cls.BLOCKED_DOMAINS:
            return {
                'valid': False,
                'reason': 'blocked_domain',
                'message': f'النطاق {domain} محظور. يرجى استخدام بريد إلكتروني رسمي',
                'message_en': f'Domain {domain} is blocked. Please use an official email',
                'domain': domain
            }
        
        # التحقق من الامتدادات المحظورة
        if tld in cls.BLOCKED_TLDS:
            return {
                'valid': False,
                'reason': 'blocked_tld',
                'message': f'الامتداد .{tld} غير مسموح. يرجى استخدام بريد إلكتروني رسمي',
                'message_en': f'TLD .{tld} is not allowed. Please use an official email',
                'tld': tld,
                'domain': domain
            }
        
        # التحقق من الكلمات المشبوهة في النطاق
        suspicious_keywords = [
            'temp', 'trash', 'spam', 'fake', 'disposable',
            'throwaway', 'guerrilla', 'mailinator', 'yopmail'
        ]
        
        for keyword in suspicious_keywords:
            if keyword in domain:
                return {
                    'valid': False,
                    'reason': 'suspicious_domain',
                    'message': 'هذا البريد الإلكتروني يبدو مؤقتاً أو غير رسمي',
                    'message_en': 'This email appears to be temporary or unofficial',
                    'domain': domain
                }
        
        # التحقق من النطاقات المسموحة صراحة
        if domain in cls.ALLOWED_DOMAINS or tld in cls.ALLOWED_DOMAINS:
            return {
                'valid': True,
                'reason': 'allowed_domain',
                'message': 'بريد إلكتروني صالح',
                'message_en': 'Valid email',
                'domain': domain,
                'official': True
            }
        
        # نطاقات أخرى (مسموحة بشكل افتراضي ولكن غير مؤكدة)
        return {
            'valid': True,
            'reason': 'unknown_domain',
            'message': 'بريد إلكتروني صالح',
            'message_en': 'Valid email',
            'domain': domain,
            'official': False,
            'warning': 'هذا النطاق غير معروف. يفضل استخدام بريد إلكتروني رسمي'
        }
    
    @classmethod
    def is_official_email(cls, email: str) -> bool:
        """
        Check if email is from official domain
        
        Args:
            email: Email address
            
        Returns:
            True if official, False otherwise
        """
        result = cls.validate_email(email)
        return result.get('valid', False) and result.get('official', False)
    
    @classmethod
    def get_blocked_domains_list(cls) -> List[str]:
        """Get list of blocked domains"""
        return sorted(list(cls.BLOCKED_DOMAINS))
    
    @classmethod
    def get_allowed_domains_list(cls) -> List[str]:
        """Get list of allowed domains"""
        return sorted(list(cls.ALLOWED_DOMAINS))
    
    @classmethod
    def add_blocked_domain(cls, domain: str) -> None:
        """Add domain to blocked list"""
        cls.BLOCKED_DOMAINS.add(domain.lower())
    
    @classmethod
    def remove_blocked_domain(cls, domain: str) -> None:
        """Remove domain from blocked list"""
        cls.BLOCKED_DOMAINS.discard(domain.lower())
    
    @classmethod
    def add_allowed_domain(cls, domain: str) -> None:
        """Add domain to allowed list"""
        cls.ALLOWED_DOMAINS.add(domain.lower())
    
    @classmethod
    def remove_allowed_domain(cls, domain: str) -> None:
        """Remove domain from allowed list"""
        cls.ALLOWED_DOMAINS.discard(domain.lower())


# مثيل عام
email_validator = EmailDomainValidator()
