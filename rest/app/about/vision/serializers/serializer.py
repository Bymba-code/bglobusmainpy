from rest_framework import serializers
from app.models.models import VisionBlock, VisionBlockTitleTranslations, VisionBlockDescTranslations, Language
import json
import os
from django.conf import settings
import uuid

class VisionBlockTitleTranslationsSerializer(serializers.ModelSerializer):
    language_id = serializers.IntegerField(write_only=True, required=False)
    language = serializers.SerializerMethodField(read_only=True)
    
    class Meta:
        model = VisionBlockTitleTranslations
        fields = [
            'id', 'language', 'language_id', 'title', 'fontcolor', 
            'fontsize', 'fontweight', 'fontfamily', 'letterspace'
        ]
        read_only_fields = ['id']
    
    def get_language(self, obj):
        if obj.language:
            return {
                'id': obj.language.id,
                'lang_code': obj.language.lang_code,
                'lang_name': obj.language.lang_name
            }
        return None


class VisionBlockDescTranslationsSerializer(serializers.ModelSerializer):
    language_id = serializers.IntegerField(write_only=True, required=False)
    language = serializers.SerializerMethodField(read_only=True)
    
    class Meta:
        model = VisionBlockDescTranslations
        fields = [
            'id', 'language', 'language_id', 'desc', 'fontcolor', 
            'fontsize', 'fontweight', 'fontfamily', 'letterspace'
        ]
        read_only_fields = ['id']
    
    def get_language(self, obj):
        if obj.language:
            return {
                'id': obj.language.id,
                'lang_code': obj.language.lang_code,
                'lang_name': obj.language.lang_name
            }
        return None


class VisionBlockReadSerializer(serializers.ModelSerializer):
    """Serializer for reading VisionBlock with all translations"""
    title_translations = VisionBlockTitleTranslationsSerializer(
        source='visionblocktitletranslations_set', 
        many=True, 
        read_only=True
    )
    desc_translations = VisionBlockDescTranslationsSerializer(
        source='visionblockdesctranslations_set', 
        many=True, 
        read_only=True
    )
    
    class Meta:
        model = VisionBlock
        fields = [
            'id', 'file', 'file_ratio', 'visible',
            'title_translations', 'desc_translations'
        ]


class VisionBlockWriteSerializer(serializers.ModelSerializer):
    """Serializer for creating/updating VisionBlock with translations and image upload"""
    title_translations = VisionBlockTitleTranslationsSerializer(many=True, required=False)
    desc_translations = VisionBlockDescTranslationsSerializer(many=True, required=False)
    file = serializers.ImageField(required=False, allow_null=True, write_only=True)
    
    class Meta:
        model = VisionBlock
        fields = [
            'id', 'file', 'file_ratio', 'visible',
            'title_translations', 'desc_translations'
        ]
        read_only_fields = ['id']
    
    def _save_image(self, image_file):
        """Зургийг хадгалаад файлын нэрийг буцаах"""
        upload_dir = os.path.join(settings.MEDIA_ROOT, 'vision_blocks')
        os.makedirs(upload_dir, exist_ok=True)
        
        ext = os.path.splitext(image_file.name)[1].lower()
        filename = f"{uuid.uuid4()}{ext}"
        
        filepath = os.path.join(upload_dir, filename)
        with open(filepath, 'wb+') as destination:
            for chunk in image_file.chunks():
                destination.write(chunk)
        
        return filename
    
    def _delete_image(self, filename):
        """Хуучин зургийг устгах"""
        if filename:
            clean_filename = filename.replace('media/', '').replace('vision_blocks/', '')
            image_path = os.path.join(settings.MEDIA_ROOT, 'vision_blocks', clean_filename)
            if os.path.exists(image_path):
                try:
                    os.remove(image_path)
                    print(f"✅ Vision image deleted: {clean_filename}")
                except Exception as e:
                    print(f"❌ Error deleting vision image: {e}")
    
    def create(self, validated_data):
        title_translations_data = validated_data.pop('title_translations', [])
        desc_translations_data = validated_data.pop('desc_translations', [])
        image_file = validated_data.pop('file', None)
        
        # Handle image upload
        if image_file:
            filename = self._save_image(image_file)
            validated_data['file'] = filename
            print(f"✅ Vision image saved: {filename}")
        
        # Create VisionBlock
        vision_block = VisionBlock.objects.create(**validated_data)
        
        # Create title translations
        for title_data in title_translations_data:
            language_id = title_data.pop('language_id', None)
            if language_id:
                VisionBlockTitleTranslations.objects.create(
                    vision_block=vision_block,
                    language_id=language_id,
                    **title_data
                )
        
        # Create desc translations
        for desc_data in desc_translations_data:
            language_id = desc_data.pop('language_id', None)
            if language_id:
                VisionBlockDescTranslations.objects.create(
                    vision_block=vision_block,
                    language_id=language_id,
                    **desc_data
                )
        
        return vision_block
    
    def update(self, instance, validated_data):
        title_translations_data = validated_data.pop('title_translations', None)
        desc_translations_data = validated_data.pop('desc_translations', None)
        image_file = validated_data.pop('file', None)
        
        # Handle image update
        if image_file:
            # Delete old image
            if instance.file:
                self._delete_image(instance.file)
            # Save new image
            filename = self._save_image(image_file)
            validated_data['file'] = filename
            print(f"✅ Vision image updated: {filename}")
        
        # Update VisionBlock fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Update title translations
        if title_translations_data is not None:
            # Delete existing title translations
            instance.visionblocktitletranslations_set.all().delete()
            
            # Create new title translations
            for title_data in title_translations_data:
                language_id = title_data.pop('language_id', None)
                if language_id:
                    VisionBlockTitleTranslations.objects.create(
                        vision_block=instance,
                        language_id=language_id,
                        **title_data
                    )
        
        # Update desc translations
        if desc_translations_data is not None:
            # Delete existing desc translations
            instance.visionblockdesctranslations_set.all().delete()
            
            # Create new desc translations
            for desc_data in desc_translations_data:
                language_id = desc_data.pop('language_id', None)
                if language_id:
                    VisionBlockDescTranslations.objects.create(
                        vision_block=instance,
                        language_id=language_id,
                        **desc_data
                    )
        
        return instance
    
    def to_representation(self, instance):
        """Use read serializer for response"""
        return VisionBlockReadSerializer(instance).data