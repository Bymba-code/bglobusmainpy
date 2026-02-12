from rest_framework import serializers
from app.models.models import Timeline, TimelineTranslations


class TimelineTranslationsReadSerializer(serializers.ModelSerializer):
    language_code = serializers.CharField(source='language.lang_code', read_only=True)
    language_name = serializers.CharField(source='language.lang_name', read_only=True)
    
    class Meta:
        model = TimelineTranslations
        fields = [
            'id', 'language', 'language_code', 'language_name',
            'title', 'title_color', 'shortdesc', 'shortdesc_color',
            'fulldesc', 'fulldesc_color'
        ]


class TimelineReadSerializer(serializers.ModelSerializer):
    translations = serializers.SerializerMethodField()
    
    def get_translations(self, obj):
        """Get translations using proper related name"""
        translations = obj.timelinetranslations_set.all()
        return TimelineTranslationsReadSerializer(translations, many=True).data
    
    class Meta:
        model = Timeline
        fields = ['id', 'year', 'order', 'color', 'visible', 'translations']