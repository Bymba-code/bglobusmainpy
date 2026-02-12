from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.core.files.storage import default_storage
from django.db import transaction
import uuid
import os
import json
from django.db.models import Prefetch  

from app.models.models import AboutPage, AboutPageMedia, AboutPageSection, AboutPageSectionTranslations, AboutPageBlock, AboutPageTranslations, Language, Timeline, CoreValue, VisionBlock
from app.about.aboutcontent.serializers.read import AboutPageReadSerializer
from app.about.aboutcontent.serializers.write import AboutPageWriteSerializer
from app.about.timeline.serializers.read import TimelineReadSerializer
from app.about.timeline.serializers.write import TimelineWriteSerializer
from app.about.corevalue.serializers.read import CoreValueReadSerializer
from app.about.corevalue.serializers.write import CoreValueWriteSerializer
from app.about.vision.serializers.serializer import VisionBlockReadSerializer, VisionBlockWriteSerializer



class AboutPageViewSet(viewsets.ModelViewSet):
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    
    def get_queryset(self):
        return AboutPage.objects.prefetch_related(
            Prefetch(
                'aboutpagesection_set', 
                queryset=AboutPageSection.objects.prefetch_related(
                    'aboutpagesectiontranslations_set__language',
                    Prefetch(
                        'aboutpageblock_set',
                        queryset=AboutPageBlock.objects.prefetch_related(
                            'aboutpagetranslations_set__language'
                        )
                    )
                )
            ),
            'aboutpagemedia_set'
        ).all()
    
    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return AboutPageWriteSerializer
        return AboutPageReadSerializer
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = AboutPageReadSerializer(
            queryset, 
            many=True,
            context={'request': request}
        )
        return Response(serializer.data)
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = AboutPageReadSerializer(
            instance,
            context={'request': request}
        )
        return Response(serializer.data)
    
    @transaction.atomic
    def create(self, request, *args, **kwargs):
        try:
            uploaded_files = {}
            for key, file in request.FILES.items():
                if key.startswith('media_'):
                    try:
                        index = int(key.split('_')[1])
                        uploaded_files[index] = file
                    except (IndexError, ValueError):
                        continue
            
            data = request.data.copy()
            media = data.get('media', '[]')
            if isinstance(media, str):
                media = json.loads(media)
            
            for i, media_item in enumerate(media):
                if i in uploaded_files:
                    file = uploaded_files[i]
                    from django.conf import settings
                    upload_dir = os.path.join(settings.MEDIA_ROOT, 'about')
                    os.makedirs(upload_dir, exist_ok=True)
                    
                    ext = os.path.splitext(file.name)[1].lower()
                    filename = f"{uuid.uuid4()}{ext}"
                    
                    filepath = os.path.join(upload_dir, filename)
                    with open(filepath, 'wb+') as destination:
                        for chunk in file.chunks():
                            destination.write(chunk)
                    
                    media_item['file'] = filename
                    print(f"✅ Media {i} saved: {filename}")
            
            data['media'] = media
            
            # Serialize and save
            serializer = AboutPageWriteSerializer(data=data)
            serializer.is_valid(raise_exception=True)
            instance = serializer.save()
            
            read_serializer = AboutPageReadSerializer(
                instance,
                context={'request': request}
            )
            return Response(read_serializer.data, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            print(f"❌ Create error: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @transaction.atomic
    def update(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            
            uploaded_files = {}
            for key, file in request.FILES.items():
                if key.startswith('media_'):
                    try:
                        index = int(key.split('_')[1])
                        uploaded_files[index] = file
                    except (IndexError, ValueError):
                        continue
            
            data = request.data.copy()
            
            media = data.get('media', '[]')
            if isinstance(media, str):
                media = json.loads(media)
            
            for i, media_item in enumerate(media):
                if i in uploaded_files:
                    file = uploaded_files[i]
                    from django.conf import settings
                    upload_dir = os.path.join(settings.MEDIA_ROOT, 'about')
                    os.makedirs(upload_dir, exist_ok=True)
                    
                    ext = os.path.splitext(file.name)[1].lower()
                    filename = f"{uuid.uuid4()}{ext}"
                    
                    filepath = os.path.join(upload_dir, filename)
                    with open(filepath, 'wb+') as destination:
                        for chunk in file.chunks():
                            destination.write(chunk)
                    
                    media_item['file'] = filename
                    print(f"✅ Media {i} updated: {filename}")
            
            data['media'] = media
            
            serializer = AboutPageWriteSerializer(instance, data=data, partial=False)
            serializer.is_valid(raise_exception=True)
            instance = serializer.save()
            
            read_serializer = AboutPageReadSerializer(
                instance,
                context={'request': request}
            )
            return Response(read_serializer.data)
            
        except Exception as e:
            print(f"❌ Алдаа гарлаа: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            
            from django.conf import settings
            for media in instance.aboutpagemedia_set.all():
                if media.file:
                    clean_filename = media.file.replace('media/', '').replace('about/', '')
                    image_path = os.path.join(settings.MEDIA_ROOT, 'about', clean_filename)
                    if os.path.exists(image_path):
                        try:
                            os.remove(image_path)
                            print(f"✅ Media file deleted: {clean_filename}")
                        except Exception as e:
                            print(f"❌ Error deleting media file: {e}")
            
            instance.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
            
        except Exception as e:
            print(f"❌ Delete error: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=True, methods=['post'])
    def toggle_active(self, request, pk=None):
        instance = self.get_object()
        instance.active = not instance.active
        instance.save()
        
        serializer = AboutPageReadSerializer(
            instance,
            context={'request': request}
        )
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def active(self, request):
        instance = self.get_queryset().filter(active=True).first()
        if not instance:
            return Response(
                {'error': 'No active about page found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = AboutPageReadSerializer(
            instance,
            context={'request': request}
        )
        return Response(serializer.data)
    


class TimelineViewSet(viewsets.ModelViewSet):
    parser_classes = [JSONParser]
    
    def get_queryset(self):
        return Timeline.objects.prefetch_related(
            'timelinetranslations_set__language'
        ).all().order_by('order', 'year')
    
    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return TimelineWriteSerializer
        return TimelineReadSerializer
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = TimelineReadSerializer(queryset, many=True)
        return Response(serializer.data)
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = TimelineReadSerializer(instance)
        return Response(serializer.data)
    
    @transaction.atomic
    def create(self, request, *args, **kwargs):
        try:
            serializer = TimelineWriteSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            instance = serializer.save()
            
            read_serializer = TimelineReadSerializer(instance)
            return Response(read_serializer.data, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            print(f"❌ Create error: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @transaction.atomic
    def update(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            
            serializer = TimelineWriteSerializer(instance, data=request.data, partial=False)
            serializer.is_valid(raise_exception=True)
            instance = serializer.save()
            
            # Return updated instance
            read_serializer = TimelineReadSerializer(instance)
            return Response(read_serializer.data)
            
        except Exception as e:
            print(f"❌ Update error: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @transaction.atomic
    def partial_update(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            
            serializer = TimelineWriteSerializer(instance, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            instance = serializer.save()
            
            read_serializer = TimelineReadSerializer(instance)
            return Response(read_serializer.data)
            
        except Exception as e:
            print(f"❌ Partial update error: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            instance.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
            
        except Exception as e:
            print(f"❌ Delete error: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=True, methods=['post'])
    def toggle_visible(self, request, pk=None):
        instance = self.get_object()
        instance.visible = not instance.visible
        instance.save()
        
        serializer = TimelineReadSerializer(instance)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def visible(self, request):
        queryset = self.get_queryset().filter(visible=True)
        serializer = TimelineReadSerializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def reorder(self, request):
        try:
            orders = request.data.get('orders', [])
            
            if not orders:
                return Response(
                    {'error': 'orders field is required'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            with transaction.atomic():
                for item in orders:
                    timeline_id = item.get('id')
                    new_order = item.get('order')
                    
                    if timeline_id is None or new_order is None:
                        continue
                    
                    try:
                        timeline = Timeline.objects.get(id=timeline_id)
                        timeline.order = new_order
                        timeline.save()
                    except Timeline.DoesNotExist:
                        continue
            
            queryset = self.get_queryset()
            serializer = TimelineReadSerializer(queryset, many=True)
            return Response(serializer.data)
            
        except Exception as e:
            print(f"❌ Reorder error: {str(e)}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
        
class CoreValueViewSet(viewsets.ModelViewSet):
    queryset = CoreValue.objects.all().order_by('index')
    parser_classes = (MultiPartParser, FormParser, JSONParser)

    def get_serializer_class(self):
        if self.action in ['list', 'retrieve']:
            return CoreValueReadSerializer
        return CoreValueWriteSerializer

    def create(self, request, *args, **kwargs):
        write_serializer = CoreValueWriteSerializer(data=request.data)
        write_serializer.is_valid(raise_exception=True)
        instance = write_serializer.save()
        
        read_serializer = CoreValueReadSerializer(instance)
        headers = self.get_success_headers(read_serializer.data)
        
        return Response(
            read_serializer.data,
            status=status.HTTP_201_CREATED,
            headers=headers
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        
        write_serializer = CoreValueWriteSerializer(
            instance, 
            data=request.data, 
            partial=partial
        )
        write_serializer.is_valid(raise_exception=True)
        instance = write_serializer.save()
        
        read_serializer = CoreValueReadSerializer(instance)
        return Response(read_serializer.data)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        read_serializer = CoreValueReadSerializer(instance)
        data = read_serializer.data
        
        from app.models.models import CoreValueTitleTranslations
        CoreValueTitleTranslations.objects.filter(corevalue=instance.id).delete()
        
        instance.delete()
        
        return Response(
            {
                "message": "Core Value амжилттай устгагдлаа",
                "deleted_data": data
            },
            status=status.HTTP_200_OK
        )
    
class VisionBlockViewSet(viewsets.ModelViewSet):

    queryset = VisionBlock.objects.all()
    
    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return VisionBlockWriteSerializer
        return VisionBlockReadSerializer
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = VisionBlockReadSerializer(queryset, many=True)
        return Response(serializer.data)
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = VisionBlockReadSerializer(instance)
        return Response(serializer.data)
    
    def create(self, request, *args, **kwargs):
       
        serializer = VisionBlockWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    def update(self, request, *args, **kwargs):
   
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = VisionBlockWriteSerializer(
            instance, 
            data=request.data, 
            partial=partial
        )
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)
    
    def partial_update(self, request, *args, **kwargs):
 
        kwargs['partial'] = True
        return self.update(request, *args, **kwargs)
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response(status=status.HTTP_204_NO_CONTENT)
    
    @action(detail=True, methods=['get'])
    def translations(self, request, pk=None):

        vision_block = self.get_object()
        title_translations = VisionBlockTitleTranslations.objects.filter(
            vision_block=vision_block
        )
        desc_translations = VisionBlockDescTranslations.objects.filter(
            vision_block=vision_block
        )
        
        return Response({
            'title_translations': VisionBlockTitleTranslationsSerializer(
                title_translations, many=True
            ).data,
            'desc_translations': VisionBlockDescTranslationsSerializer(
                desc_translations, many=True
            ).data
        })
    
    @action(detail=False, methods=['get'])
    def visible_only(self, request):

        queryset = self.get_queryset().filter(visible=True)
        serializer = VisionBlockReadSerializer(queryset, many=True)
        return Response(serializer.data)


from rest_framework.decorators import api_view
from django.shortcuts import get_object_or_404


@api_view(['GET', 'POST'])
def vision_block_list_create(request):
    if request.method == 'GET':
        vision_blocks = VisionBlock.objects.all()
        serializer = VisionBlockReadSerializer(vision_blocks, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        serializer = VisionBlockWriteSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def vision_block_detail(request, pk):
    vision_block = get_object_or_404(VisionBlock, pk=pk)
    
    if request.method == 'GET':
        serializer = VisionBlockReadSerializer(vision_block)
        return Response(serializer.data)
    
    elif request.method in ['PUT', 'PATCH']:
        partial = request.method == 'PATCH'
        serializer = VisionBlockWriteSerializer(
            vision_block, 
            data=request.data, 
            partial=partial
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'DELETE':
        vision_block.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
