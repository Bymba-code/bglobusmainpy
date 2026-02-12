from rest_framework import serializers
from app.models.models import (
    CoreValue, 
    CoreValueTitleTranslations,
    CoreValueDescTranslations,
    Language
)


class CoreValueTitleTranslationsWriteSerializer(serializers.ModelSerializer):
    """Write serializer for CoreValue title translations"""
    language = serializers.PrimaryKeyRelatedField(
        queryset=Language.objects.all()
    )
    
    class Meta:
        model = CoreValueTitleTranslations
        fields = (
            'language', 'title', 'fontcolor', 'fontsize', 
            'fontweight', 'fontfamily', 'letterspace'
        )


class CoreValueDescTranslationsWriteSerializer(serializers.ModelSerializer):
    """Write serializer for CoreValue description translations"""
    language = serializers.PrimaryKeyRelatedField(
        queryset=Language.objects.all()
    )
    
    class Meta:
        model = CoreValueDescTranslations
        fields = (
            'language', 'desc', 'fontcolor', 'fontsize', 
            'fontweight', 'fontfamily', 'letterspace'
        )


class CoreValueWriteSerializer(serializers.ModelSerializer):
    """Write serializer for CoreValue with nested translations"""
    title_translations = CoreValueTitleTranslationsWriteSerializer(many=True)
    desc_translations = CoreValueDescTranslationsWriteSerializer(many=True, required=False)
    
    class Meta:
        model = CoreValue
        fields = ('id', 'index', 'visible', 'title_translations', 'desc_translations')
        read_only_fields = ('id',)
    
    def create(self, validated_data):
        """Create CoreValue with translations"""
        title_translations_data = validated_data.pop('title_translations')
        desc_translations_data = validated_data.pop('desc_translations', [])
        
        # Create the core value
        core_value = CoreValue.objects.create(**validated_data)
        
        # Create title translations
        for translation_data in title_translations_data:
            CoreValueTitleTranslations.objects.create(
                corevalue=core_value,
                **translation_data
            )
        
        # Create description translations
        for translation_data in desc_translations_data:
            CoreValueDescTranslations.objects.create(
                corevalue=core_value,
                **translation_data
            )
        
        return core_value
    
    def update(self, instance, validated_data):
        """Update CoreValue with translations"""
        title_translations_data = validated_data.pop('title_translations', None)
        desc_translations_data = validated_data.pop('desc_translations', None)
        
        # Update core value fields
        instance.index = validated_data.get('index', instance.index)
        instance.visible = validated_data.get('visible', instance.visible)
        instance.save()
        
        # Update title translations
        if title_translations_data is not None:
            CoreValueTitleTranslations.objects.filter(corevalue=instance).delete()
            
            for translation_data in title_translations_data:
                CoreValueTitleTranslations.objects.create(
                    corevalue=instance,
                    **translation_data
                )
        
        # Update description translations
        if desc_translations_data is not None:
            CoreValueDescTranslations.objects.filter(corevalue=instance).delete()
            
            for translation_data in desc_translations_data:
                CoreValueDescTranslations.objects.create(
                    corevalue=instance,
                    **translation_data
                )
        
        return instance