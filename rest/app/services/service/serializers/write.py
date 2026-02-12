from rest_framework import serializers
from app.models.models import Services, ServicesTranslations

class ServicesTranslationWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServicesTranslations
        fields = ("id", "language", "title", "description")

class ServicesWriteSerializer(serializers.ModelSerializer):
    translations = ServicesTranslationWriteSerializer(
        many=True,
        required=False,
        source='servicestranslations_set'
    )
    
    class Meta:
        model = Services
        fields = ("id", "translations")
    
    def create(self, validated_data):
        translations_data = validated_data.pop('servicestranslations_set', [])
        service = Services.objects.create(**validated_data)
        
        for translation_data in translations_data:
            ServicesTranslations.objects.create(
                service=service,
                **translation_data
            )
        
        return service
    
    def update(self, instance, validated_data):
        translations_data = validated_data.pop('servicestranslations_set', None)
        
        instance.save()
        
        if translations_data is not None:
            instance.servicestranslations_set.all().delete()
            
            for translation_data in translations_data:
                ServicesTranslations.objects.create(
                    service=instance,
                    **translation_data
                )
        
        return instance