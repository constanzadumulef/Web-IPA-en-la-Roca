from django.utils import timezone
from rest_framework import serializers

from web.models import ChurchEvent


class ChurchEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChurchEvent
        fields = ("id", "title", "date", "repeat_weekly", "description", "location", "link", "is_published")
        read_only_fields = ("id",)

    def validate(self, attrs):
        title = attrs.get("title", getattr(self.instance, "title", ""))
        date = attrs.get("date", getattr(self.instance, "date", None))
        published = attrs.get("is_published", getattr(self.instance, "is_published", True))
        if published and date and date <= timezone.now():
            raise serializers.ValidationError({"date": "Los eventos publicados deben tener fecha futura."})
        duplicate = ChurchEvent.objects.filter(title__iexact=title.strip(), date=date, is_published=True)
        if published and self.instance:
            duplicate = duplicate.exclude(pk=self.instance.pk)
        if published and date and duplicate.exists():
            raise serializers.ValidationError({"title": "Ya existe un evento publicado con ese horario."})
        return attrs
