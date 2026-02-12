from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from django.shortcuts import get_object_or_404

from rest_framework.parsers import MultiPartParser, FormParser
from app.models.models import Document, Collateral, Conditions, Pages, Branches, HrPolicy, JobTranslations, Jobs
from app.utilities.document.serializers.read import DocumentReadSerializer
from app.utilities.document.serializers.write import DocumentWriteSerializer
from app.utilities.collateral.serializers.read import CollateralReadSerializer
from app.utilities.collateral.serializers.write import CollateralWriteSerializer
from app.utilities.conditions.serializers.read import ConditionReadSerializer
from app.utilities.conditions.serializers.write import ConditionWriteSerializer
from app.utilities.pages.serializers.read import PagesReadSerializer
from app.utilities.pages.serializers.write import PagesWriteSerializer
from app.utilities.branch.serializers.read import BranchesReadSerializer
from app.utilities.branch.serializers.write import BranchesWriteSerializer
from app.utilities.hrpolicy.serializers.read import  HrPolicyReadSerializer
from app.utilities.hrpolicy.serializers.write import HrPolicyWriteSerializer
from app.utilities.jobs.serializers.read import JobReadSerializer
from app.utilities.jobs.serializers.write import JobWriteSerializer


class DocumentViewSet(viewsets.ModelViewSet):
    queryset = Document.objects.all().prefetch_related(
        "documenttranslation_set",
        "documenttranslation_set__language"
    )

    def get_serializer_class(self):
        if self.action in ['list', 'retrieve']:
            return DocumentReadSerializer
        return DocumentWriteSerializer

    def create(self, request, *args, **kwargs):
        write_serializer = DocumentWriteSerializer(data=request.data)
        write_serializer.is_valid(raise_exception=True)
        instance = write_serializer.save()
        
        read_serializer = DocumentReadSerializer(instance)
        headers = self.get_success_headers(read_serializer.data)
        
        return Response(
            read_serializer.data,
            status=status.HTTP_201_CREATED,
            headers=headers
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        
        write_serializer = DocumentWriteSerializer(
            instance, 
            data=request.data, 
            partial=partial
        )
        write_serializer.is_valid(raise_exception=True)
        instance = write_serializer.save()
        
        read_serializer = DocumentReadSerializer(instance)
        return Response(read_serializer.data)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        read_serializer = DocumentReadSerializer(instance)
        data = read_serializer.data
        
        instance.delete()
        
        return Response(
            {
                "message": "Document амжилттай устгагдлаа",
                "deleted_data": data
            },
            status=status.HTTP_200_OK
        )
    
class CollateralViewSet(viewsets.ModelViewSet):
    queryset = Collateral.objects.all().prefetch_related(
        "collateraltranslation_set",
        "collateraltranslation_set__language"
    )

    def get_serializer_class(self):
        if self.action in ['list', 'retrieve']:
            return CollateralReadSerializer
        return CollateralWriteSerializer

    def create(self, request, *args, **kwargs):
        write_serializer = CollateralWriteSerializer(data=request.data)
        write_serializer.is_valid(raise_exception=True)
        instance = write_serializer.save()
        
        read_serializer = CollateralReadSerializer(instance)
        headers = self.get_success_headers(read_serializer.data)
        
        return Response(
            read_serializer.data,
            status=status.HTTP_201_CREATED,
            headers=headers
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        
        write_serializer = CollateralWriteSerializer(
            instance, 
            data=request.data, 
            partial=partial
        )
        write_serializer.is_valid(raise_exception=True)
        instance = write_serializer.save()
        
        read_serializer = CollateralReadSerializer(instance)
        return Response(read_serializer.data)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        read_serializer = CollateralReadSerializer(instance)
        data = read_serializer.data
        
        instance.delete()
        
        return Response(
            {
                "message": "Collateral амжилттай устгагдлаа",
                "deleted_data": data
            },
            status=status.HTTP_200_OK
        )
    
class ConditionViewSet(viewsets.ModelViewSet):
    queryset = Conditions.objects.all().prefetch_related(
        "conditiontranslations_set",
        "conditiontranslations_set__language"
    )

    def get_serializer_class(self):
        if self.action in ['list', 'retrieve']:
            return ConditionReadSerializer
        return ConditionWriteSerializer

    def create(self, request, *args, **kwargs):
        write_serializer = ConditionWriteSerializer(data=request.data)
        write_serializer.is_valid(raise_exception=True)
        instance = write_serializer.save()
        
        read_serializer = ConditionReadSerializer(instance)
        headers = self.get_success_headers(read_serializer.data)
        
        return Response(
            read_serializer.data,
            status=status.HTTP_201_CREATED,
            headers=headers
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        
        write_serializer = ConditionWriteSerializer(
            instance, 
            data=request.data, 
            partial=partial
        )
        write_serializer.is_valid(raise_exception=True)
        instance = write_serializer.save()
        
        read_serializer = ConditionReadSerializer(instance)
        return Response(read_serializer.data)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        read_serializer = ConditionReadSerializer(instance)
        data = read_serializer.data
        
        instance.delete()
        
        return Response(
            {
                "message": "Condition амжилттай устгагдлаа",
                "deleted_data": data
            },
            status=status.HTTP_200_OK
        )
    

class PagesViewSet(viewsets.ModelViewSet):
    queryset = Pages.objects.all().prefetch_related(
        "pagetitletranslations_set",
        "pagetitletranslations_set__language",
        "pagedescriptiontranslations_set",
        "pagedescriptiontranslations_set__language"
    )

    def get_serializer_class(self):
        if self.action in ['list', 'retrieve']:
            return PagesReadSerializer
        return PagesWriteSerializer
    
    def create(self, request, *args, **kwargs):
        write_serializer = PagesWriteSerializer(data=request.data)
        write_serializer.is_valid(raise_exception=True)
        instance = write_serializer.save()
        
        read_serializer = PagesReadSerializer(instance)
        headers = self.get_success_headers(read_serializer.data)
        
        return Response(
            read_serializer.data,
            status=status.HTTP_201_CREATED,
            headers=headers
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        
        write_serializer = PagesWriteSerializer(
            instance, 
            data=request.data, 
            partial=partial
        )
        write_serializer.is_valid(raise_exception=True)
        instance = write_serializer.save()
        
        read_serializer = PagesReadSerializer(instance)
        return Response(read_serializer.data)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        read_serializer = PagesReadSerializer(instance)
        data = read_serializer.data
        
        instance.delete()
        
        return Response(
            {
                "message": "Page амжилттай устгагдлаа",
                "deleted_data": data
            },
            status=status.HTTP_200_OK
        )
    

class BranchesViewSet(viewsets.ModelViewSet):
    queryset = Branches.objects.all().prefetch_related("branchphone_set")
    parser_classes = (MultiPartParser, FormParser)  

    def get_serializer_class(self):
        if self.action in ['list', 'retrieve']:
            return BranchesReadSerializer
        return BranchesWriteSerializer

    def create(self, request, *args, **kwargs):
        write_serializer = BranchesWriteSerializer(data=request.data)
        write_serializer.is_valid(raise_exception=True)
        instance = write_serializer.save()
        
        read_serializer = BranchesReadSerializer(instance)
        headers = self.get_success_headers(read_serializer.data)
        
        return Response(
            read_serializer.data,
            status=status.HTTP_201_CREATED,
            headers=headers
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        
        write_serializer = BranchesWriteSerializer(
            instance, 
            data=request.data, 
            partial=partial
        )
        write_serializer.is_valid(raise_exception=True)
        instance = write_serializer.save()
        
        read_serializer = BranchesReadSerializer(instance)
        return Response(read_serializer.data)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        read_serializer = BranchesReadSerializer(instance)
        data = read_serializer.data
        
        if instance.image:
            clean_filename = instance.image.replace('media/', '').replace('branches/', '')
            image_path = os.path.join(settings.MEDIA_ROOT, 'branches', clean_filename)
            if os.path.exists(image_path):
                try:
                    os.remove(image_path)
                except Exception as e:
                    print(f"Error deleting image: {e}")
        
        instance.delete()
        
        return Response(
            {
                "message": "Branch амжилттай устгагдлаа",
                "deleted_data": data
            },
            status=status.HTTP_200_OK
        )
    queryset = Branches.objects.all().prefetch_related(
        "branchphone_set"
    )

    def get_serializer_class(self):
        if self.action in ['list', 'retrieve']:
            return BranchesReadSerializer
        return BranchesWriteSerializer

    def create(self, request, *args, **kwargs):
        write_serializer = BranchesWriteSerializer(data=request.data)
        write_serializer.is_valid(raise_exception=True)
        instance = write_serializer.save()
        
        read_serializer = BranchesReadSerializer(instance)
        headers = self.get_success_headers(read_serializer.data)
        
        return Response(
            read_serializer.data,
            status=status.HTTP_201_CREATED,
            headers=headers
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        
        write_serializer = BranchesWriteSerializer(
            instance, 
            data=request.data, 
            partial=partial
        )
        write_serializer.is_valid(raise_exception=True)
        instance = write_serializer.save()
        
        read_serializer = BranchesReadSerializer(instance)
        return Response(read_serializer.data)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        read_serializer = BranchesReadSerializer(instance)
        data = read_serializer.data
        
        instance.delete()
        
        return Response(
            {
                "message": "Branch амжилттай устгагдлаа",
                "deleted_data": data
            },
            status=status.HTTP_200_OK
        )
    

class HrPolicyViewSet(viewsets.ModelViewSet):
    queryset = HrPolicy.objects.all().prefetch_related(
        'hrpolicytranslations_set',
        'hrpolicytranslations_set__language'
    ).order_by('-created_at')
    
    def get_serializer_class(self):
        if self.action in ['list', 'retrieve']:
            return HrPolicyReadSerializer
        return HrPolicyWriteSerializer
    
    def create(self, request, *args, **kwargs):
        write_serializer = HrPolicyWriteSerializer(
            data=request.data,
            context={'request': request}
        )
        write_serializer.is_valid(raise_exception=True)
        instance = write_serializer.save()
        
        read_serializer = HrPolicyReadSerializer(
            instance,
            context={'request': request}
        )
        headers = self.get_success_headers(read_serializer.data)
        
        return Response(
            read_serializer.data,
            status=status.HTTP_201_CREATED,
            headers=headers
        )
    
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        
        write_serializer = HrPolicyWriteSerializer(
            instance,
            data=request.data,
            partial=partial,
            context={'request': request}
        )
        write_serializer.is_valid(raise_exception=True)
        instance = write_serializer.save()
        
        read_serializer = HrPolicyReadSerializer(
            instance,
            context={'request': request}
        )
        return Response(read_serializer.data)
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        read_serializer = HrPolicyReadSerializer(
            instance,
            context={'request': request}
        )
        data = read_serializer.data
        
        instance.delete()
        
        return Response(
            {
                "message": "HR Policy амжилттай устгагдлаа",
                "deleted_data": data
            },
            status=status.HTTP_200_OK
        )
    
    @action(detail=False, methods=['get'])
    def active(self, request):
        """Get only active policies"""
        active_policies = self.queryset.filter(active=True)
        serializer = HrPolicyReadSerializer(
            active_policies,
            many=True,
            context={'request': request}
        )
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def toggle_active(self, request, pk=None):
        """Toggle active status"""
        instance = self.get_object()
        instance.active = not instance.active
        instance.save()
        
        serializer = HrPolicyReadSerializer(
            instance,
            context={'request': request}
        )
        return Response(serializer.data)
    

class JobViewSet(viewsets.ViewSet):

    
    def list(self, request):

        queryset = Jobs.objects.all().order_by('-date')
        serializer = JobReadSerializer(queryset, many=True)
        return Response(serializer.data)
    
    def create(self, request):
      
        serializer = JobWriteSerializer(data=request.data)
        
        if serializer.is_valid():
            job = serializer.save()
            read_serializer = JobReadSerializer(job)
            return Response(read_serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def retrieve(self, request, pk=None):

        job = get_object_or_404(Jobs, pk=pk)
        serializer = JobReadSerializer(job)
        return Response(serializer.data)
    
    def update(self, request, pk=None):

        job = get_object_or_404(Jobs, pk=pk)
        serializer = JobWriteSerializer(job, data=request.data)
        
        if serializer.is_valid():
            job = serializer.save()
            read_serializer = JobReadSerializer(job)
            return Response(read_serializer.data)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def partial_update(self, request, pk=None):

        job = get_object_or_404(Jobs, pk=pk)
        serializer = JobWriteSerializer(job, data=request.data, partial=True)
        
        if serializer.is_valid():
            job = serializer.save()
            read_serializer = JobReadSerializer(job)
            return Response(read_serializer.data)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def destroy(self, request, pk=None):

        job = get_object_or_404(Jobs, pk=pk)
        job.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    
    @action(detail=False, methods=['get'])
    def active(self, request):
        queryset = Jobs.objects.filter(status=1).order_by('-date')
        serializer = JobReadSerializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_type(self, request):
  
        job_type = request.query_params.get('type')
        if not job_type:
            return Response(
                {"error": "Алдаа гарлаа."},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = Jobs.objects.filter(type=job_type).order_by('-date')
        serializer = JobReadSerializer(queryset, many=True)
        return Response(serializer.data)