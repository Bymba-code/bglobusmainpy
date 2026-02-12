from rest_framework import serializers
from app.models.models import (
    AboutPage, AboutPageMedia, AboutPageSection, 
    AboutPageSectionTranslations, AboutPageBlock, 
    AboutPageTranslations
)


class AboutPageTranslationsReadSerializer(serializers.ModelSerializer):
    language_code = serializers.CharField(source='language.lang_code', read_only=True)
    language_name = serializers.CharField(source='language.lang_name', read_only=True)
    
    class Meta:
        model = AboutPageTranslations
        fields = [
            'id', 'language', 'language_code', 'language_name',
            'content', 'fontcolor', 'fontsize', 'fontweight', 'fontfamily'
        ]


class AboutPageBlockReadSerializer(serializers.ModelSerializer):
    translations = serializers.SerializerMethodField()
    
    def get_translations(self, obj):
        """Get translations using proper related name"""
        translations = obj.aboutpagetranslations_set.all()
        return AboutPageTranslationsReadSerializer(translations, many=True).data
    
    class Meta:
        model = AboutPageBlock
        fields = ['id', 'index', 'visible', 'translations']


class AboutPageSectionTranslationsReadSerializer(serializers.ModelSerializer):
    language_code = serializers.CharField(source='language.lang_code', read_only=True)
    language_name = serializers.CharField(source='language.lang_name', read_only=True)
    
    class Meta:
        model = AboutPageSectionTranslations
        fields = [
            'id', 'language', 'language_code', 'language_name',
            'title', 'color', 'fontsize', 'fontweight', 'fontfamily'
        ]


class AboutPageSectionReadSerializer(serializers.ModelSerializer):
    translations = serializers.SerializerMethodField()
    blocks = serializers.SerializerMethodField()
    
    def get_translations(self, obj):
        """Get translations using proper related name"""
        translations = obj.aboutpagesectiontranslations_set.all()
        return AboutPageSectionTranslationsReadSerializer(translations, many=True).data
    
    def get_blocks(self, obj):
        """Get blocks using proper related name"""
        blocks = obj.aboutpageblock_set.all().order_by('index')
        return AboutPageBlockReadSerializer(blocks, many=True).data
    
    class Meta:
        model = AboutPageSection
        fields = ['id', 'index', 'visible', 'created', 'updated', 'translations', 'blocks']


class AboutPageMediaReadSerializer(serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField()
    
    def get_file_url(self, obj):
        """Generate full URL for media file"""
        if obj.file:
            request = self.context.get('request')
            if request:
                # Clean filename
                clean_filename = obj.file.replace('media/', '').replace('about/', '')
                return request.build_absolute_uri(f'/media/about/{clean_filename}')
        return None
    
    class Meta:
        model = AboutPageMedia
        fields = ['id', 'file', 'file_url', 'aspect_ratio']


class AboutPageReadSerializer(serializers.ModelSerializer):
    sections = serializers.SerializerMethodField()
    media = serializers.SerializerMethodField()
    
    def get_sections(self, obj):
        """Get sections using proper related name"""
        sections = obj.aboutpagesection_set.all().order_by('index')
        return AboutPageSectionReadSerializer(sections, many=True, context=self.context).data
    
    def get_media(self, obj):
        """Get media using proper related name"""
        media = obj.aboutpagemedia_set.all()
        return AboutPageMediaReadSerializer(media, many=True, context=self.context).data
    
    class Meta:
        model = AboutPage
        fields = ['id', 'key', 'active', 'created', 'updated', 'sections', 'media']