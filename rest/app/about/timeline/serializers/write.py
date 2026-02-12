from rest_framework import serializers
from app.models.models import Timeline, TimelineTranslations, Language


class TimelineTranslationsWriteSerializer(serializers.Serializer):
    language = serializers.PrimaryKeyRelatedField(queryset=Language.objects.all())
    title = serializers.CharField(allow_blank=True, required=False, default='')
    title_color = serializers.CharField(allow_blank=True, required=False, default='#000000')
    shortdesc = serializers.CharField(allow_blank=True, required=False, default='')
    shortdesc_color = serializers.CharField(allow_blank=True, required=False, default='#000000')
    fulldesc = serializers.CharField(allow_blank=True, required=False, default='')
    fulldesc_color = serializers.CharField(allow_blank=True, required=False, default='#000000')


class TimelineWriteSerializer(serializers.Serializer):
    year = serializers.CharField(required=True, max_length=10)
    order = serializers.IntegerField(default=0)
    color = serializers.CharField(allow_blank=True, required=False, default='#000000')
    visible = serializers.BooleanField(default=True)
    translations = TimelineTranslationsWriteSerializer(many=True)
    
    def validate_year(self, value):
        import re
        if not re.match(r'^\d{4}$', value):
            raise serializers.ValidationError("Year must be a 4-digit number")
        return value
    
    def validate(self, data):
        translations = data.get('translations', [])
        if not translations:
            raise serializers.ValidationError("At least one translation is required")
        return data
    
    def create(self, validated_data):
        translations_data = validated_data.pop('translations', [])
        
        timeline = Timeline.objects.create(**validated_data)
        
        for translation_data in translations_data:
            language_instance = translation_data.pop('language')
            TimelineTranslations.objects.create(
                timeline=timeline,
                language=language_instance,
                **translation_data
            )
        
        return timeline
    
    def update(self, instance, validated_data):
        translations_data = validated_data.pop('translations', None)
        
        instance.year = validated_data.get('year', instance.year)
        instance.order = validated_data.get('order', instance.order)
        instance.color = validated_data.get('color', instance.color)
        instance.visible = validated_data.get('visible', instance.visible)
        instance.save()
        
        if translations_data is not None:
            instance.timelinetranslations_set.all().delete()
            
            for translation_data in translations_data:
                language_instance = translation_data.pop('language')
                TimelineTranslations.objects.create(
                    timeline=instance,
                    language=language_instance,
                    **translation_data
                )
        
        return instance