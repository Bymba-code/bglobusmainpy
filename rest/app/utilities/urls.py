from rest_framework.routers import DefaultRouter
from app.utilities.views import CollateralViewSet, ConditionViewSet, DocumentViewSet, PagesViewSet, BranchesViewSet, HrPolicyViewSet, JobViewSet

router = DefaultRouter()

router.register(r"document", DocumentViewSet, basename="document")
router.register(r"collateral", CollateralViewSet, basename="collateral")
router.register(r"condition", ConditionViewSet, basename="condition")
router.register(r"page", PagesViewSet, basename="page")
router.register(r"branch", BranchesViewSet, basename="branch")
router.register(r"hrpolicy", HrPolicyViewSet, basename="hrpolicy")
router.register(r"jobs", JobViewSet, basename="jobs")

urlpatterns = router.urls
