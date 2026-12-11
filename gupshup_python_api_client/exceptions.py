from datetime import datetime, timezone
from email.utils import parsedate_to_datetime


class ApiClientException(Exception):
	"""Handle All API Client Exceptions"""


class RequestApiException(ApiClientException):
	"""Handle Request Exceptions"""

	# set by the request binder for HTTP error responses
	status_code = None
	headers = {}

	@property
	def retry_after(self):
		"""
		Seconds to wait before retrying, from the Retry-After header
		(delay in seconds or an HTTP-date), None if missing or invalid
		"""
		value = None
		for key, header_value in (self.headers or {}).items():
			if str(key).lower() == 'retry-after':
				value = str(header_value).strip()
				break

		if not value:
			return None

		try:
			return max(0.0, float(value))
		except ValueError:
			pass

		try:
			retry_at = parsedate_to_datetime(value)
		except (TypeError, ValueError, IndexError):
			return None
		if retry_at is None:
			return None
		if retry_at.tzinfo is None:
			retry_at = retry_at.replace(tzinfo=timezone.utc)

		return max(0.0, (retry_at - datetime.now(timezone.utc)).total_seconds())


class FormatterException(ApiClientException):
	"""Handle Formatter Exceptions"""


class PaginationException(ApiClientException):
	"""Handle Pagination Exceptions"""
