from django.urls import path
from .views import (
    ProfileView,
    UserProfileView,
    ParentView,
    UserParentView,
    ParentAddView,
    ParentEditView,
    ParentDeleteView,
    MyProfileDetailView,
    UserProfileDetailView,
    AchievementView,
    UserAchievementView,
    DeletePhotoView,
    AchievementAddView,
    AchievementEditView,
    AchievementDeleteView,
    AchievementModerateView,
    ModeratorUserListView,
    UserAchievementEditView, BenefitModerateView, BenefitDeleteView, BenefitEditView, BenefitAddView, BenefitView, UserBenefitEditView,
    UserBenefitView
)

urlpatterns = [
    path("profile/", ProfileView.as_view(), name="profile_view"),
    path("profile/delete-photo/", DeletePhotoView.as_view(), name="profile_delete_photo"),
    path("profile/details/", MyProfileDetailView.as_view(), name="profile_detail_view"),

    path("achievements/", AchievementView.as_view(), name="achievement_list"),
    path("achievement/add/", AchievementAddView.as_view(), name="achievement_create"),
    path("achievement/<uuid:pk>/edit/", AchievementEditView.as_view(), name="achievement_edit"),
    path("achievement/<uuid:pk>/delete/", AchievementDeleteView.as_view(), name="achievement_delete"),
    path("achievement/<uuid:pk>/moderate/", AchievementModerateView.as_view(), name="achievement_moderate"),

    path("benefits/", BenefitView.as_view(), name="benefit_list"),
    path("benefit/add/", BenefitAddView.as_view(), name="benefit_create"),
    path("benefit/<uuid:pk>/edit/", BenefitEditView.as_view(), name="benefit_edit"),
    path("benefit/<uuid:pk>/delete/", BenefitDeleteView.as_view(), name="benefit_delete"),
    path("benefit/<uuid:pk>/moderate/", BenefitModerateView.as_view(), name="benefit_moderate"),

    path("parents/", ParentView.as_view(), name="parent_list"),
    path("parent/add/", ParentAddView.as_view(), name="parent_create"),
    path("parent/<uuid:pk>/edit/", ParentEditView.as_view(), name="parent_edit"),
    path("parent/<uuid:pk>/delete/", ParentDeleteView.as_view(), name="parent_delete"),

    path("moderator/users/", ModeratorUserListView.as_view(), name="user_list_moderator"),

    path("user/<uuid:pk>/profile/", UserProfileView.as_view(), name="user_profile_view"),
    path("user/<uuid:pk>/profile/details/", UserProfileDetailView.as_view(), name="user_profile_detail_view"),

    path("user/<uuid:pk>/achievements/", UserAchievementView.as_view(), name="user_achievement_list"),
    path("user/<uuid:user_pk>/achievements/<uuid:achievement_pk>/edit/", UserAchievementEditView.as_view(), name="user_achievement_edit"),

    path("user/<uuid:pk>/benefits/", UserBenefitView.as_view(), name="user_benefit_list"),
    path("user/<uuid:user_pk>/benefits/<uuid:benefit_pk>/edit/", UserBenefitEditView.as_view(), name="user_benefit_edit"),

    path("user/<uuid:pk>/parents/", UserParentView.as_view(), name="user_parent_list"),
]
