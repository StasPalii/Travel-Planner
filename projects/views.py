from rest_framework import viewsets
from rest_framework.exceptions import ValidationError

from .serializers import PlaceSerializer, ProjectSerializer
from .models import Place, Project
from .services import check_places_limit, update_project_status, validate_project_deletion, validate_place_exists


class PlaceViewSet(viewsets.ModelViewSet):
    queryset = Place.objects.all()
    serializer_class = PlaceSerializer

    def perform_create(self, serializer):
        project = serializer.validated_data['project']
        external_id = serializer.validated_data['external_id']

        try:
            validate_place_exists(external_id)
            check_places_limit(project)
        except ValueError as e:
            raise ValidationError({"detail": str(e)})

        instance = serializer.save()
        update_project_status(instance.project)

    def perform_update(self, serializer):
        instance = serializer.save()
        update_project_status(instance.project)

    def perform_destroy(self, instance):
        project = instance.project
        instance.delete()
        update_project_status(project)

    def get_queryset(self):
        queryset = Place.objects.all()
        project_id = self.request.query_params.get('project')
        if project_id is not None:
            queryset = queryset.filter(project_id=project_id)
        return queryset


class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer

    def perform_destroy(self, instance):
        try:
            validate_project_deletion(instance)
        except ValueError as e:
            raise ValidationError({"detail": str(e)})
        instance.delete()