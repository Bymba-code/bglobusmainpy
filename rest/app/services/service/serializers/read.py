from rest_framework import serializers
from app.models.models import Services, ServicesTranslations

class ServicesTranslationReadSerializer(serializers.ModelSerializer):
    language = serializers.PrimaryKeyRelatedField(read_only=True)
    
    class Meta:
        model = ServicesTranslations
        fields = ("id", "language", "title", "description")


class ServicesReadSerializer(serializers.ModelSerializer):
    translations = ServicesTranslationReadSerializer(
        many=True,
        read_only=True,
        source='servicestranslations_set'
    )
    
    class Meta:
        model = Services
        fields = ("id", "translations")