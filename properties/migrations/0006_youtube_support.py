from django.db import migrations, models


class Migration(migrations.Migration):

    # This sheet continues right after the last one you already have (0005)
    dependencies = [
        ('properties', '0005_alter_property_state_alter_propertymedia_media_type'),
    ]

    operations = [
        # The new "shelf": where the pasted YouTube link is stored
        migrations.AddField(
            model_name='propertymedia',
            name='youtube_url',
            field=models.URLField(blank=True, default='', help_text='Paste a YouTube link (leave empty when uploading a file)'),
        ),
        # "file" may now be empty (a YouTube row has no file)
        migrations.AlterField(
            model_name='propertymedia',
            name='file',
            field=models.FileField(blank=True, help_text='Upload an image or video (leave empty for a YouTube link)', upload_to='property_media/'),
        ),
        # "YouTube link" is now one of the media types
        migrations.AlterField(
            model_name='propertymedia',
            name='media_type',
            field=models.CharField(choices=[('image', 'Image'), ('video', 'Video'), ('youtube', 'YouTube link')], max_length=10),
        ),
    ]
