"""
OpenTelemetry initialization for Polls application.
Configures TracerProvider, MeterProvider, and automatic instrumentation.
"""

import os
from opentelemetry import trace, metrics
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.instrumentation.django import DjangoInstrumentor
from opentelemetry.instrumentation.psycopg import PsycopgInstrumentor
from opentelemetry.instrumentation.logging import LoggingInstrumentor


def init_telemetry():
    """
    Initialize OpenTelemetry for the application.
    Should be called once per process (or per gunicorn worker via post_fork hook).
    """
    
    # Get configuration from environment
    service_name = os.getenv("OTEL_SERVICE_NAME", "polls")
    service_version = os.getenv("OTEL_SERVICE_VERSION", "1.0.0")
    otlp_endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317")
    
    # Create Resource with service metadata
    resource = Resource.create({
        "service.name": service_name,
        "service.version": service_version,
    })
    
    # Configure TracerProvider (for distributed tracing)
    otlp_trace_exporter = OTLPSpanExporter(endpoint=otlp_endpoint)
    trace_provider = TracerProvider(resource=resource)
    trace_provider.add_span_processor(BatchSpanProcessor(otlp_trace_exporter))
    trace.set_tracer_provider(trace_provider)
    
    # Configure MeterProvider (for metrics)
    otlp_metric_exporter = OTLPMetricExporter(endpoint=otlp_endpoint)
    metric_reader = PeriodicExportingMetricReader(otlp_metric_exporter)
    meter_provider = MeterProvider(resource=resource, metric_readers=[metric_reader])
    metrics.set_meter_provider(meter_provider)
    
    # Enable automatic instrumentation
    DjangoInstrumentor().instrument()
    PsycopgInstrumentor().instrument()
    LoggingInstrumentor().instrument()
