import re
from urllib.parse import parse_qs, urlparse
#from django.contrib.auth import admin

from django.core.exceptions import ValidationError
from django.db import models

from .storage import PropertyMediaStorage

NIGERIA_STATES = [
    ('Abia', 'Abia'),
    ('Adamawa', 'Adamawa'),
    ('Akwa Ibom', 'Akwa Ibom'),
    ('Anambra', 'Anambra'),
    ('Bauchi', 'Bauchi'),
    ('Bayelsa', 'Bayelsa'),
    ('Benue', 'Benue'),
    ('Borno', 'Borno'),
    ('Cross River', 'Cross River'),
    ('Delta', 'Delta'),
    ('Ebonyi', 'Ebonyi'),
    ('Edo', 'Edo'),
    ('Ekiti', 'Ekiti'),
    ('Enugu', 'Enugu'),
    ('FCT', 'Federal Capital Territory'),
    ('Gombe', 'Gombe'),
    ('Imo', 'Imo'),
    ('Jigawa', 'Jigawa'),
    ('Kaduna', 'Kaduna'),
    ('Kano', 'Kano'),
    ('Katsina', 'Katsina'),
    ('Kebbi', 'Kebbi'),
    ('Kogi', 'Kogi'),
    ('Kwara', 'Kwara'),
    ('Lagos', 'Lagos'),
    ('Nasarawa', 'Nasarawa'),
    ('Niger', 'Niger'),
    ('Ogun', 'Ogun'),
    ('Ondo', 'Ondo'),
    ('Osun', 'Osun'),
    ('Oyo', 'Oyo'),
    ('Plateau', 'Plateau'),
    ('Rivers', 'Rivers'),
    ('Sokoto', 'Sokoto'),
    ('Taraba', 'Taraba'),
    ('Yobe', 'Yobe'),
    ('Zamfara', 'Zamfara'),
]


class Property(models.Model):
    PROPERTY_TYPES = [
        ('commercial', 'Commercial'),
        ('residential', 'Residential'),
        ('land', 'Land'),
    ]

    title = models.CharField(max_length=255, help_text="Enter the title of the property")
    area = models.CharField(max_length=100, help_text="e.g. Lekki Phase 1, Victoria Island, Ikeja")
    state = models.CharField(max_length=100, choices=NIGERIA_STATES, default="Lagos")
    price = models.DecimalField(max_digits=12, decimal_places=2, help_text="Enter the price of the property")
    property_type = models.CharField(max_length=50, choices=PROPERTY_TYPES, help_text="Select the type of property")
    description = models.TextField(help_text="Enter a description of the property")
    main_image = models.ImageField(upload_to='properties/', help_text="Upload the main image of the property")
    whatsapp_number = models.CharField(
        max_length=15,
        default='+2340000000000',
        help_text="Enter the agent's WhatsApp number in international format (e.g. +234XXXXXXXXXX)",
    )
    is_available = models.BooleanField(default=True, help_text="Is the property available for sale?")
    created_at = models.DateTimeField(auto_now_add=True)

    file = models.FileField(upload_to='property_media/',storage=PropertyMediaStorage(),blank=True,help_text="Upload an image or video (leave empty for a YouTube link)",)
    class Meta:
        verbose_name_plural = "Properties"

    def full_location(self):
        return f"{self.area}, {self.state}"

    def __str__(self):
        return f"{self.title} - {self.full_location()}"


class PropertyMedia(models.Model):
    MEDIA_TYPES = [
        ('image', 'Image'),
        ('video', 'Video'),
        ('youtube', 'YouTube link'),
    ]

    property = models.ForeignKey(Property, related_name='media_items', on_delete=models.CASCADE)
    file = models.FileField(
        upload_to='property_media/',
        blank=True,
        help_text="Upload an image or video (leave empty for a YouTube link)",
    )
    youtube_url = models.URLField(
        blank=True,
        default='',
        help_text="Paste a YouTube link (leave empty when uploading a file)",
    )
    media_type = models.CharField(max_length=10, choices=MEDIA_TYPES)

    class Meta:
        verbose_name_plural = "Property Media Files"

    def __str__(self):
        return f"{self.property.title} {self.media_type}"

    def youtube_id(self):
        raw_url = (self.youtube_url or '').strip()
        if not raw_url:
            return ''

        parsed = urlparse(raw_url)
        host = (parsed.hostname or '').lower()
        for prefix in ('www.', 'm.', 'music.'):
            host = host.removeprefix(prefix)

        video_id = ''
        if host == 'youtu.be':
            video_id = parsed.path.lstrip('/').split('/')[0]
        elif host in ('youtube.com', 'youtube-nocookie.com'):
            if parsed.path == '/watch':
                video_id = parse_qs(parsed.query).get('v', [''])[0]
            else:
                parts = [p for p in parsed.path.strip('/').split('/') if p]
                if len(parts) >= 2 and parts[0] in ('embed', 'shorts', 'live', 'v'):
                    video_id = parts[1]

        return video_id if re.fullmatch(r'[A-Za-z0-9_-]{11}', video_id) else ''

    def youtube_embed_url(self):
        vid = self.youtube_id()
        return f"https://www.youtube.com/embed/{vid}?rel=0&playsinline=1" if vid else ''

    def youtube_thumbnail(self):
        vid = self.youtube_id()
        return f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg" if vid else ''

    def clean(self):
        super().clean()
        if self.media_type == 'youtube':
            if not self.youtube_url:
                raise ValidationError({'youtube_url': "Paste a YouTube link, or change the type."})
            if not self.youtube_id():
                raise ValidationError({'youtube_url': "That doesn't look like a valid YouTube video link."})
        elif not self.file:
            raise ValidationError({'file': "Upload a file, or change the type to YouTube link."})