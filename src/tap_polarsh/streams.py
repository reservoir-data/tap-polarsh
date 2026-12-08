"""Stream type classes for tap-polarsh.

Copyright (c) 2024 Edgar Ramírez-Mondragón
"""

from __future__ import annotations

from importlib import resources
from typing import TYPE_CHECKING, Any, override

from singer_sdk import OpenAPISchema, StreamSchema

from tap_polarsh import openapi
from tap_polarsh.client import PolarStream

if TYPE_CHECKING:
    from collections.abc import Iterable

    from singer_sdk.helpers.types import Context
    from singer_sdk.streams.rest import HTTPRequest, PageContext

OPENAPI_SCHEMA = OpenAPISchema(resources.files(openapi) / "openapi.json")


class Organizations(PolarStream):
    """Organizations stream."""

    name = "organizations"
    path = "/api/v1/organizations"

    schema = StreamSchema(OPENAPI_SCHEMA, key="Organization")

    @override
    def get_http_request(self, *, page: PageContext) -> HTTPRequest:
        req = super().get_http_request(page=page)
        req.params["is_member"] = self.config.get("is_member", False)
        return req

    @override
    def generate_child_contexts(
        self,
        record: dict[str, Any],
        context: Context | None,
    ) -> Iterable[dict[str, Any] | None]:
        yield {
            "organization_id": record["id"],
        }


class _OrganizationStream(PolarStream):
    """Base class for organization streams."""

    parent_stream_type = Organizations

    @override
    def get_http_request(self, *, page: PageContext) -> HTTPRequest:
        assert page.stream_context is not None  # ruff: ignore[assert]

        req = super().get_http_request(page=page)
        req.params["organization_id"] = page.stream_context["organization_id"]
        return req


class CheckoutLinks(_OrganizationStream):
    """Checkout links stream."""

    name = "checkout_links"
    path = "/api/v1/checkout-links"

    schema = StreamSchema(OPENAPI_SCHEMA, key="CheckoutLink")


class Products(_OrganizationStream):
    """Products stream."""

    name = "products"
    path = "/api/v1/products"

    schema = StreamSchema(OPENAPI_SCHEMA, key="Product")


class Subscriptions(_OrganizationStream):
    """Subscriptions stream."""

    name = "subscriptions"
    path = "/api/v1/subscriptions"

    schema = StreamSchema(OPENAPI_SCHEMA, key="Subscription")


class Orders(_OrganizationStream):
    """Orders stream."""

    name = "orders"
    path = "/api/v1/orders"

    schema = StreamSchema(OPENAPI_SCHEMA, key="Order")


class _BenefitsStream(_OrganizationStream):
    """Base class for benefit streams, one per benefit type."""

    path = "/api/v1/benefits"

    benefit_type: str
    """The value of the `type` filter, from the `BenefitType` enum."""

    @override
    def get_http_request(self, *, page: PageContext) -> HTTPRequest:
        req = super().get_http_request(page=page)
        req.params["type"] = self.benefit_type
        return req


class BenefitsCustom(_BenefitsStream):
    """Custom benefits stream."""

    name = "benefits_custom"
    benefit_type = "custom"

    schema = StreamSchema(OPENAPI_SCHEMA, key="BenefitCustom")


class BenefitsDiscord(_BenefitsStream):
    """Discord benefits stream."""

    name = "benefits_discord"
    benefit_type = "discord"

    schema = StreamSchema(OPENAPI_SCHEMA, key="BenefitDiscord")


class BenefitsGitHubRepository(_BenefitsStream):
    """GitHub repository benefits stream."""

    name = "benefits_github_repository"
    benefit_type = "github_repository"

    schema = StreamSchema(OPENAPI_SCHEMA, key="BenefitGitHubRepository")


class BenefitsDownloadables(_BenefitsStream):
    """Downloadables benefits stream."""

    name = "benefits_downloadables"
    benefit_type = "downloadables"

    schema = StreamSchema(OPENAPI_SCHEMA, key="BenefitDownloadables")


class BenefitsLicenseKeys(_BenefitsStream):
    """License keys benefits stream."""

    name = "benefits_license_keys"
    benefit_type = "license_keys"

    schema = StreamSchema(OPENAPI_SCHEMA, key="BenefitLicenseKeys")


class BenefitsMeterCredit(_BenefitsStream):
    """Meter credit benefits stream."""

    name = "benefits_meter_credit"
    benefit_type = "meter_credit"

    schema = StreamSchema(OPENAPI_SCHEMA, key="BenefitMeterCredit")


class BenefitsFeatureFlag(_BenefitsStream):
    """Feature flag benefits stream."""

    name = "benefits_feature_flag"
    benefit_type = "feature_flag"

    schema = StreamSchema(OPENAPI_SCHEMA, key="BenefitFeatureFlag")


class BenefitsSlackSharedChannel(_BenefitsStream):
    """Slack shared channel benefits stream."""

    name = "benefits_slack_shared_channel"
    benefit_type = "slack_shared_channel"

    schema = StreamSchema(OPENAPI_SCHEMA, key="BenefitSlackSharedChannel")


class BenefitGrants(_OrganizationStream):
    """Benefit grants stream, across all benefits of an organization."""

    name = "benefit_grants"
    path = "/api/v1/benefit-grants"

    schema = StreamSchema(OPENAPI_SCHEMA, key="BenefitGrant")
