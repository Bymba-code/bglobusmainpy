from rest_framework import serializers
from app.models.models import (
    AboutPage, AboutPageMedia, AboutPageSection, 
    AboutPageSectionTranslations, AboutPageBlock, 
    AboutPageTranslations, Language
)
import json
import os
from django.conf import settings
import uuid


class AboutPageTranslationsWriteSerializer(serializers.Serializer):
    language = serializers.PrimaryKeyRelatedField(queryset=Language.objects.all())
    content = serializers.CharField(allow_blank=True, required=False, default='')
    fontcolor = serializers.CharField(allow_blank=True, required=False, default='#000000')
    fontsize = serializers.CharField(allow_blank=True, required=False, default='16')
    fontweight = serializers.CharField(allow_blank=True, required=False, default='400')
    fontfamily = serializers.CharField(allow_blank=True, required=False, default='Roboto')


class AboutPageBlockWriteSerializer(serializers.Serializer):
    index = serializers.IntegerField(default=0)
    visible = serializers.BooleanField(default=True)
    translations = AboutPageTranslationsWriteSerializer(many=True)


class AboutPageSectionTranslationsWriteSerializer(serializers.Serializer):
    language = serializers.PrimaryKeyRelatedField(queryset=Language.objects.all())
    title = serializers.CharField(allow_blank=True, required=False, default='')
    color = serializers.CharField(allow_blank=True, required=False, default='#000000')
    fontsize = serializers.CharField(allow_blank=True, required=False, default='32')
    fontweight = serializers.CharField(allow_blank=True, required=False, default='700')
    fontfamily = serializers.CharField(allow_blank=True, required=False, default='Roboto')


class AboutPageSectionWriteSerializer(serializers.Serializer):
    index = serializers.IntegerField(default=0)
    visible = serializers.BooleanField(default=True)
    translations = AboutPageSectionTranslationsWriteSerializer(many=True)
    blocks = AboutPageBlockWriteSerializer(many=True, required=False, allow_empty=True)


class AboutPageMediaWriteSerializer(serializers.Serializer):
    file = serializers.CharField(required=False, allow_blank=True)
    aspect_ratio = serializers.CharField(required=False, allow_blank=True, default='16:9')


class AboutPageWriteSerializer(serializers.Serializer):
    key = serializers.CharField(required=True, max_length=255)
    active = serializers.BooleanField(default=True)
    sections = AboutPageSectionWriteSerializer(many=True, required=False, allow_empty=True)
    media = serializers.CharField(required=False, allow_blank=True)  # JSON string
    
    def validate_key(self, value):
        """Ensure key contains only lowercase letters and underscores"""
        import re
        if not re.match(r'^[a-z_]+$', value):
            raise serializers.ValidationError(
                "Key must contain only lowercase letters and underscores"
            )
        return value
    
    def validate_media(self, value):
        """Validate media JSON string"""
        if not value:
            return []
        
        try:
            media_data = json.loads(value) if isinstance(value, str) else value
            
            if not isinstance(media_data, list):
                raise serializers.ValidationError("Media must be a list")
            
            return media_data
        except json.JSONDecodeError:
            raise serializers.ValidationError("Invalid JSON format for media")
    
    def validate(self, data):
        """Validate at least one section has translations"""
        sections = data.get('sections', [])
        if sections:
            for section in sections:
                translations = section.get('translations', [])
                if not translations:
                    raise serializers.ValidationError(
                        "Each section must have at least one translation"
                    )
        return data
    
    def _save_image(self, image_file):
        """Save image and return filename"""
        upload_dir = os.path.join(settings.MEDIA_ROOT, 'about')
        os.makedirs(upload_dir, exist_ok=True)
        
        ext = os.path.splitext(image_file.name)[1].lower()
        filename = f"{uuid.uuid4()}{ext}"
        
        filepath = os.path.join(upload_dir, filename)
        with open(filepath, 'wb+') as destination:
            for chunk in image_file.chunks():
                destination.write(chunk)
        
        return filename
    
    def _delete_image(self, filename):
        """Delete old image"""
        if filename:
            clean_filename = filename.replace('media/', '').replace('about/', '')
            image_path = os.path.join(settings.MEDIA_ROOT, 'about', clean_filename)
            if os.path.exists(image_path):
                try:
                    os.remove(image_path)
                    print(f"✅ Image deleted: {clean_filename}")
                except Exception as e:
                    print(f"❌ Error deleting image: {e}")

    def create(self, validated_data):
        sections_data = validated_data.pop('sections', [])
        media_data = validated_data.pop('media', [])
        
        # Create AboutPage
        about_page = AboutPage.objects.create(**validated_data)
        
        # Create Media
        for media_item in media_data:
            AboutPageMedia.objects.create(about=about_page, **media_item)
        
        # Create Sections
        for section_data in sections_data:
            translations_data = section_data.pop('translations', [])
            blocks_data = section_data.pop('blocks', [])
            
            section = AboutPageSection.objects.create(page=about_page, **section_data)
            
            # Create Section Translations
            for translation_data in translations_data:
                language_instance = translation_data.pop('language')
                AboutPageSectionTranslations.objects.create(
                    section=section,
                    language=language_instance,
                    **translation_data
                )
            
            # Create Blocks
            for block_data in blocks_data:
                block_translations_data = block_data.pop('translations', [])
                
                block = AboutPageBlock.objects.create(section=section, **block_data)
                
                # Create Block Translations
                for block_translation_data in block_translations_data:
                    language_instance = block_translation_data.pop('language')
                    AboutPageTranslations.objects.create(
                        block=block,
                        language=language_instance,
                        **block_translation_data
                    )
        
        return about_page

    def update(self, instance, validated_data):
        sections_data = validated_data.pop('sections', None)
        media_data = validated_data.pop('media', None)
        
        # Update AboutPage fields
        instance.key = validated_data.get('key', instance.key)
        instance.active = validated_data.get('active', instance.active)
        instance.save()
        
        # Update Media
        if media_data is not None:
            # Delete old media files
            for old_media in instance.aboutpagemedia_set.all():
                if old_media.file:
                    self._delete_image(old_media.file)
            
            # Delete old media records
            instance.aboutpagemedia_set.all().delete()
            
            # Create new media
            for media_item in media_data:
                AboutPageMedia.objects.create(about=instance, **media_item)
        
        # Update Sections
        if sections_data is not None:
            # Delete existing sections (cascade will delete blocks and translations)
            instance.aboutpagesection_set.all().delete()
            
            # Create new sections
            for section_data in sections_data:
                translations_data = section_data.pop('translations', [])
                blocks_data = section_data.pop('blocks', [])
                
                section = AboutPageSection.objects.create(page=instance, **section_data)
                
                # Create Section Translations
                for translation_data in translations_data:
                    language_instance = translation_data.pop('language')
                    AboutPageSectionTranslations.objects.create(
                        section=section,
                        language=language_instance,
                        **translation_data
                    )
                
                # Create Blocks
                for block_data in blocks_data:
                    block_translations_data = block_data.pop('translations', [])
                    
                    block = AboutPageBlock.objects.create(section=section, **block_data)
                    
                    # Create Block Translations
                    for block_translation_data in block_translations_data:
                        language_instance = block_translation_data.pop('language')
                        AboutPageTranslations.objects.create(
                            block=block,
                            language=language_instance,
                            **block_translation_data
                        )
        
        return instance