from rest_framework.throttling import UserRateThrottle


class AiRequestRateThrottle(UserRateThrottle):
    scope = "ai_requests"
