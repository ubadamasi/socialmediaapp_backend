"""
Two-step sign-in endpoints, under /api/v1/auth/mfa/ (see mfa.services for the flow).

During sign-in (no JWT yet; the "mfa_token" from POST /auth/token/ proves the password step):
    POST verify/          {mfa_token, code}  -> JWT pair (code: authenticator code or a recovery code)
    POST setup/           {mfa_token}        -> secret, otpauth URI, QR code
    POST setup/confirm/   {mfa_token, code}  -> JWT pair + ten recovery codes (shown once)
Signed in (self-service):
    GET  status/                             -> enabled, required, recovery codes left
    POST setup/, setup/confirm/ without mfa_token (enrol by choice; JWT not reissued)
    POST recovery-codes/  {code}             -> ten new recovery codes
    POST disable/         {password, code}   -> only where the role does not require MFA
Errors are 400 {"detail", "code"} so the console's session handling (401/403) is not triggered. Every outcome is
recorded in the audit trail (auth.mfa.*).
"""
from rest_framework import status as http
from rest_framework.exceptions import APIException, NotAuthenticated, PermissionDenied
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from audit.models import AuditEvent
from audit.services import record

from . import services
from .services import MFAError, PURPOSE_SETUP, PURPOSE_VERIFY

SUCCESS, FAILURE = AuditEvent.Outcome.SUCCESS, AuditEvent.Outcome.FAILURE


class MFAFailed(APIException):
    status_code = http.HTTP_400_BAD_REQUEST

    def __init__(self, error: MFAError):
        super().__init__(detail={"detail": error.message, "code": error.code})


class _MfaView(APIView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "mfa"


class _ChallengeView(_MfaView):
    """Reached with the sign-in challenge (no JWT) or, where allowed, signed in."""

    permission_classes = [AllowAny]
    allow_signed_in = False

    def subject(self, request, purpose):
        token = request.data.get("mfa_token")
        if token:
            try:
                return services.read_challenge(token, purpose), True
            except MFAError as error:
                record(f"auth.mfa.{self.audit_name}", outcome=FAILURE, request=request,
                       details={"reason": error.code})
                raise MFAFailed(error)
        if self.allow_signed_in and request.user and request.user.is_authenticated:
            return request.user, False
        raise NotAuthenticated("Sign in first.")


class VerifyView(_ChallengeView):
    audit_name = "verify"

    def post(self, request):
        user, _ = self.subject(request, PURPOSE_VERIFY)
        try:
            method = services.verify(user, request.data.get("code"))
        except MFAError as error:
            record("auth.mfa.verify", outcome=FAILURE, request=request, actor=user, details={"reason": error.code})
            raise MFAFailed(error)
        record("auth.mfa.verify", outcome=SUCCESS, request=request, actor=user, details={"method": method})
        record("auth.login", outcome=SUCCESS, request=request, actor=user, details={"stage": "complete"})
        return Response(services.issue_tokens(user))


class SetupView(_ChallengeView):
    audit_name = "setup"
    allow_signed_in = True

    def post(self, request):
        user, _ = self.subject(request, PURPOSE_SETUP)
        try:
            device = services.start_setup(user)
        except MFAError as error:
            raise MFAFailed(error)
        record("auth.mfa.setup_started", outcome=SUCCESS, request=request, actor=user)
        return Response(services.provisioning(user, device))


class SetupConfirmView(_ChallengeView):
    audit_name = "enrol"
    allow_signed_in = True

    def post(self, request):
        user, during_sign_in = self.subject(request, PURPOSE_SETUP)
        try:
            codes = services.confirm_setup(user, request.data.get("code"))
        except MFAError as error:
            record("auth.mfa.enrol", outcome=FAILURE, request=request, actor=user, details={"reason": error.code})
            raise MFAFailed(error)
        record("auth.mfa.enrol", outcome=SUCCESS, request=request, actor=user)
        data = {"recovery_codes": codes}
        if during_sign_in:
            record("auth.login", outcome=SUCCESS, request=request, actor=user, details={"stage": "complete"})
            data.update(services.issue_tokens(user))
        return Response(data)


class StatusView(_MfaView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(services.status(request.user))


class RecoveryCodesView(_MfaView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            services.verify(request.user, request.data.get("code"))
        except MFAError as error:
            record("auth.mfa.recovery_codes", outcome=FAILURE, request=request, actor=request.user,
                   details={"reason": error.code})
            raise MFAFailed(error)
        codes = services.generate_recovery_codes(request.user)
        record("auth.mfa.recovery_codes", outcome=SUCCESS, request=request, actor=request.user)
        return Response({"recovery_codes": codes})


class DisableView(_MfaView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        if services.required_for(user):
            raise PermissionDenied("Two-step sign-in is required for your role and cannot be turned off.")
        if not user.check_password(str(request.data.get("password") or "")):
            record("auth.mfa.disable", outcome=FAILURE, request=request, actor=user, details={"reason": "password"})
            raise MFAFailed(MFAError("Your password is not correct.", "invalid_password"))
        try:
            services.verify(user, request.data.get("code"))
        except MFAError as error:
            record("auth.mfa.disable", outcome=FAILURE, request=request, actor=user, details={"reason": error.code})
            raise MFAFailed(error)
        services.reset(user)
        record("auth.mfa.disable", outcome=SUCCESS, request=request, actor=user)
        return Response({"enabled": False})
