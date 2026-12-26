from django.urls import path
from . import views

urlpatterns = [
    path("models/status", views.models_status, name="models-status"),
    path("farmer/options", views.farmer_options_view, name="farmer-options"),
    path("farmer/predict/crop", views.farmer_predict_crop_view, name="farmer-predict-crop"),
    path("farmer/predict/fertilizer", views.farmer_predict_fertilizer_view, name="farmer-predict-fertilizer"),
    path("farmer/screen/symptoms", views.farmer_screen_symptoms_view, name="farmer-screen-symptoms"),
    path("predict/crop", views.predict_crop_view, name="predict-crop"),
    path("fertilizer/crops", views.fertilizer_crops_view, name="fertilizer-crops"),
    path("predict/fertilizer", views.predict_fertilizer_view, name="predict-fertilizer"),
    path("predict/disease", views.predict_disease_view, name="predict-disease"),
    path("history", views.history_view, name="prediction-history"),
]
