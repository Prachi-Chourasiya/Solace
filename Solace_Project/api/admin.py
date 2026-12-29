from django.contrib import admin
from .models import UserProfile, AdminClinician, PatientRecord, GameRecord, ChatMessage, Feedback

admin.site.register(UserProfile)
admin.site.register(AdminClinician)
admin.site.register(PatientRecord)
admin.site.register(GameRecord)
admin.site.register(ChatMessage)
admin.site.register(Feedback)
