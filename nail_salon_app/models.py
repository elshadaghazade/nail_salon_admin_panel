from django.db import models


class NailSalon(models.Model):
    hostname = models.CharField(max_length=128, blank=True, null=True)
    link = models.CharField(max_length=2048, blank=True, null=True)
    gs_title = models.CharField(max_length=255, blank=True, null=True)
    gs_description = models.CharField(max_length=255, blank=True, null=True)
    gs_rank = models.IntegerField(blank=True, null=True)
    gs_global_rank = models.IntegerField(blank=True, null=True)
    social = models.CharField(max_length=128, blank=True, null=True)
    is_nail_salon_score = models.FloatField(blank=True, null=True)
    is_not_nail_salon_score = models.FloatField(blank=True, null=True)
    lh_final_display_url = models.CharField(max_length=2048, blank=True, null=True)
    lh_performance_score = models.IntegerField(blank=True, null=True)
    lh_accessibility_score = models.IntegerField(blank=True, null=True)
    lh_best_practices_score = models.IntegerField(blank=True, null=True)
    lh_seo_score = models.IntegerField(blank=True, null=True)
    lh_report_html = models.TextField(blank=True, null=True)
    lh_execution_time_ms = models.IntegerField(blank=True, null=True)
    total_execution_time_ms = models.IntegerField(blank=True, null=True)
    cms = models.CharField(max_length=255, blank=True, null=True)
    is_social_score = models.FloatField(blank=True, null=True)
    is_directory_score = models.FloatField(blank=True, null=True)
    is_booking_score = models.FloatField(blank=True, null=True)
    is_brand_score = models.FloatField(blank=True, null=True)
    is_salon_homepage_score = models.FloatField(blank=True, null=True)
    is_salon_subpage_score = models.FloatField(blank=True, null=True)
    is_http = models.BooleanField()
    city = models.CharField(max_length=64, blank=True, null=True)
    country = models.CharField(max_length=64, blank=True, null=True)
    state = models.CharField(max_length=64, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    modified_at = models.DateTimeField(blank=True, null=True, auto_now=True)

    def __str__(self) -> str:
        return f'{self.link}'

    class Meta:
        managed = False
        db_table = 'nail_salon'
        unique_together = (('hostname', 'link'),)
