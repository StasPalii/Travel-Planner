from rest_framework import serializers
from django.db import transaction
from django.db import IntegrityError

from .models import Project, Place
from .services import validate_place_exists


class PlaceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Place
        fields = '__all__'
        read_only_fields = ('project',)


class ProjectSerializer(serializers.ModelSerializer):
    places_data = serializers.ListField(
        child=serializers.DictField(), write_only=True, required=False
    )
    places = PlaceSerializer(many=True, read_only=True)

    class Meta:
        model = Project
        fields = '__all__'

    @transaction.atomic
    def create(self, validated_data):
        places_data = validated_data.pop('places_data', [])

        if len(places_data) > 10:
            raise serializers.ValidationError(
                {"places_data": "Max 10 places per project"})

        project = Project.objects.create(**validated_data)

        for place in places_data:
            external_id = place.get('external_id')

            if not external_id:
                raise serializers.ValidationError({"places_data": "external_id is mandatory"})

            try:
                validate_place_exists(external_id)
            except ValueError as e:
                raise serializers.ValidationError({"external_id": f"{external_id}: {str(e)}"})

            try:
                Place.objects.create(
                    project=project,
                    external_id=external_id,
                    name=place.get('name', f'Artwork {external_id}')
                )
            except IntegrityError:
                raise serializers.ValidationError(
                    {
                        "places_data": f"Place with external_id {external_id} added to this project"}
                )

        return project