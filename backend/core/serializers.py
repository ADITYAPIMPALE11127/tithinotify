from rest_framework import serializers


class ObservanceEntrySerializer(serializers.Serializer):
    date = serializers.CharField()
    rule = serializers.CharField()


class FestivalEntrySerializer(serializers.Serializer):
    key = serializers.CharField()
    date = serializers.CharField()
    base_observance = serializers.CharField()
    day_offset = serializers.IntegerField()


class CityCalendarSerializer(serializers.Serializer):
    name = serializers.CharField()
    lat = serializers.FloatField()
    lon = serializers.FloatField()
    observances = serializers.DictField(
        child=serializers.ListField(child=ObservanceEntrySerializer())
    )
    festivals = serializers.ListField(child=FestivalEntrySerializer())