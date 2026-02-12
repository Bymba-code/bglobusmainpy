from rest_framework import serializers
from django.db import transaction
from app.models.models import (
    Product,
    ProductTranslations,
    ProductDetails,
    ProductType,
    Language
)

class ProductDetailsWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductDetails
        fields = (
            "id",
            "amount",
            "min_fee_percent",
            "max_fee_percent",
            "min_interest_rate",
            "max_interest_rate",
            "term_months",
            "min_processing_hours",
            "max_processing_hoyrs"
        )
        read_only_fields = ("id",)

class ProductTranslationWriteSerializer(serializers.ModelSerializer):
    language = serializers.PrimaryKeyRelatedField(queryset=Language.objects.all())

    class Meta:
        model = ProductTranslations
        fields = ("id", "language", "label")
        read_only_fields = ("id",)

class ProductWriteSerializer(serializers.ModelSerializer):
    translations = ProductTranslationWriteSerializer(many=True, required=False)
    details = ProductDetailsWriteSerializer(required=False)
    product_type = serializers.PrimaryKeyRelatedField(
        queryset=ProductType.objects.all(),
        required=False,
        allow_null=True
    )

    class Meta:
        model = Product
        fields = ("id", "product_type", "translations", "details")
        read_only_fields = ("id",)

    def create(self, validated_data):
        translations_data = validated_data.pop("translations", [])
        details_data = validated_data.pop("details", None)
        
        with transaction.atomic():
            product = Product.objects.create(**validated_data)
            
            for tr in translations_data:
                ProductTranslations.objects.create(product=product, **tr)
            
            if details_data:
                ProductDetails.objects.create(product=product, **details_data)
        
        return product

    def update(self, instance, validated_data):
        translations_data = validated_data.pop("translations", None)
        details_data = validated_data.pop("details", None)
        
        with transaction.atomic():
            instance.product_type = validated_data.get("product_type", instance.product_type)
            instance.save()

            if translations_data is not None:
                instance.producttranslations_set.all().delete()
                for tr in translations_data:
                    ProductTranslations.objects.create(product=instance, **tr)
            
            if details_data is not None:
                ProductDetails.objects.filter(product=instance).delete()
                ProductDetails.objects.create(product=instance, **details_data)
        
        return instance