from rest_framework import serializers
from app.models.models import (
    CoreValue, 
    CoreValueTitleTranslations,
    CoreValueDescTranslations,
    Language
)


class CoreValueTitleTranslationsReadSerializer(serializers.ModelSerializer):
    language = serializers.SerializerMethodField()
    language_code = serializers.SerializerMethodField()
    language_name = serializers.SerializerMethodField()
    
    class Meta:
        model = CoreValueTitleTranslations
        fields = (
            'id', 'language', 'language_code', 'language_name',
            'title', 'fontcolor', 'fontsize', 'fontweight', 
            'fontfamily', 'letterspace'
        )
    
    def get_language(self, obj):
        return obj.language.id if obj.language else None
    
    def get_language_code(self, obj):
        return obj.language.lang_code if obj.language else None
    
    def get_language_name(self, obj):
        return obj.language.lang_name if obj.language else None


class CoreValueDescTranslationsReadSerializer(serializers.ModelSerializer):
    language = serializers.SerializerMethodField()
    language_code = serializers.SerializerMethodField()
    language_name = serializers.SerializerMethodField()
    
    class Meta:
        model = CoreValueDescTranslations
        fields = (
            'id', 'language', 'language_code', 'language_name',
            'desc', 'fontcolor', 'fontsize', 'fontweight', 
            'fontfamily', 'letterspace'
        )
    
    def get_language(self, obj):
        return obj.language.id if obj.language else None
    
    def get_language_code(self, obj):
        return obj.language.lang_code if obj.language else None
    
    def get_language_name(self, obj):
        return obj.language.lang_name if obj.language else None


class CoreValueReadSerializer(serializers.ModelSerializer):
    title_translations = serializers.SerializerMethodField()
    desc_translations = serializers.SerializerMethodField()
    
    class Meta:
        model = CoreValue
        fields = ('id', 'index', 'visible', 'title_translations', 'desc_translations')
    
    def get_title_translations(self, obj):
        translations = CoreValueTitleTranslations.objects.filter(
            corevalue=obj.id
        ).select_related('language')
        return CoreValueTitleTranslationsReadSerializer(translations, many=True).data
    
    def get_desc_translations(self, obj):
        translations = CoreValueDescTranslations.objects.filter(
            corevalue=obj.id
        ).select_related('language')
        return CoreValueDescTranslationsReadSerializer(translations, many=True).data