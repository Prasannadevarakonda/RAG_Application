"""
Comprehensive Unit Tests for Connector Architecture
Tests base connector, factory, health check, and specific connectors
"""

import pytest
import unittest
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime
from typing import Dict, Any, List

from base_connector import (
    BaseConnector,
    DataSourceType,
    ConnectionStatus,
    ConnectorLogger,
    retry_with_backoff,
    ConnectionFailedException,
    AuthenticationFailedException,
    DataFetchException
)
from connector_factory import ConnectorFactory, HealthCheckService, ConnectorComparator


# ============================================
# MOCK CONNECTOR FOR TESTING
# ============================================

class MockConnector(BaseConnector):
    """Mock connector for testing base functionality"""
    
    def __init__(self, connector_type: DataSourceType, config: Dict[str, Any]):
        super().__init__(connector_type, config)
        self.connect_called = False
        self.validate_called = False
        self.fetch_called = False
        self.transform_called = False
        self.should_fail = config.get('should_fail', False)
    
    def connect(self) -> Dict[str, Any]:
        self.connect_called = True
        if self.should_fail:
            self.status = ConnectionStatus.ERROR
            raise ConnectionFailedException("Mock connection failed")
        
        self.status = ConnectionStatus.CONNECTED
        self.connection_time = datetime.now()
        return {
            "status": "success",
            "message": "Mock connection successful"
        }
    
    def validate_connection(self) -> Dict[str, Any]:
        self.validate_called = True
        if self.status != ConnectionStatus.CONNECTED:
            return {
                "status": "error",
                "is_valid": False,
                "message": "Not connected"
            }
        return {
            "status": "success",
            "is_valid": True,
            "message": "Mock validation successful"
        }
    
    def fetch_data(self, query=None, filters=None, **kwargs) -> Dict[str, Any]:
        self.fetch_called = True
        if self.should_fail:
            raise DataFetchException("Mock fetch failed")
        
        mock_data = [
            {"id": 1, "title": "Test Item 1", "content": "Test content 1"},
            {"id": 2, "title": "Test Item 2", "content": "Test content 2"}
        ]
        
        self._track_request(success=True, data_count=len(mock_data))
        
        return {
            "status": "success",
            "data": mock_data,
            "count": len(mock_data),
            "metadata": {"fetch_time": datetime.now().isoformat()}
        }
    
    def transform_data(self, raw_data: List[Dict]) -> List[Dict[str, Any]]:
        self.transform_called = True
        return [
            {
                "id": f"mock_{item['id']}",
                "title": item['title'],
                "content": item['content'],
                "source": "mock",
                "source_type": "mock",
                "url": f"https://mock.com/item/{item['id']}",
                "metadata": {},
                "created_at": None,
                "updated_at": None
            }
            for item in raw_data
        ]


# ============================================
# TEST CASES: BASE CONNECTOR
# ============================================

class TestBaseConnector(unittest.TestCase):
    """Test base connector functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.config = {"test_key": "test_value"}
        self.connector = MockConnector(DataSourceType.SHAREPOINT, self.config)
    
    def test_initialization(self):
        """Test connector initialization"""
        self.assertEqual(self.connector.status, ConnectionStatus.DISCONNECTED)
        self.assertEqual(self.connector.connector_type, DataSourceType.SHAREPOINT)
        self.assertIsNone(self.connector.connection_time)
        self.assertEqual(self.connector.total_requests, 0)
    
    def test_config_validation_success(self):
        """Test successful config validation"""
        result = self.connector.validate_config(['test_key'])
        self.assertTrue(result['is_valid'])
        self.assertEqual(result['status'], 'success')
    
    def test_config_validation_failure(self):
        """Test config validation with missing fields"""
        result = self.connector.validate_config(['test_key', 'missing_key'])
        self.assertFalse(result['is_valid'])
        self.assertEqual(result['status'], 'error')
        self.assertIn('missing_key', result['missing_fields'])
    
    def test_connect_success(self):
        """Test successful connection"""
        result = self.connector.connect()
        self.assertEqual(result['status'], 'success')
        self.assertEqual(self.connector.status, ConnectionStatus.CONNECTED)
        self.assertTrue(self.connector.connect_called)
        self.assertIsNotNone(self.connector.connection_time)
    
    def test_connect_failure(self):
        """Test failed connection"""
        failing_connector = MockConnector(
            DataSourceType.SHAREPOINT,
            {"should_fail": True}
        )
        
        with self.assertRaises(ConnectionFailedException):
            failing_connector.connect()
        
        self.assertEqual(failing_connector.status, ConnectionStatus.ERROR)
    
    def test_validate_when_not_connected(self):
        """Test validation when not connected"""
        result = self.connector.validate_connection()
        self.assertFalse(result['is_valid'])
    
    def test_validate_when_connected(self):
        """Test validation when connected"""
        self.connector.connect()
        result = self.connector.validate_connection()
        self.assertTrue(result['is_valid'])
        self.assertTrue(self.connector.validate_called)
    
    def test_fetch_data_success(self):
        """Test successful data fetch"""
        self.connector.connect()
        result = self.connector.fetch_data()
        
        self.assertEqual(result['status'], 'success')
        self.assertIn('data', result)
        self.assertEqual(result['count'], 2)
        self.assertTrue(self.connector.fetch_called)
        self.assertEqual(self.connector.total_requests, 1)
        self.assertEqual(self.connector.total_data_fetched, 2)
    
    def test_fetch_data_failure(self):
        """Test failed data fetch"""
        failing_connector = MockConnector(
            DataSourceType.SHAREPOINT,
            {"should_fail": True}
        )
        failing_connector.connect()  # Will fail but status set
        failing_connector.status = ConnectionStatus.CONNECTED  # Force connected for test
        
        with self.assertRaises(DataFetchException):
            failing_connector.fetch_data()
    
    def test_transform_data(self):
        """Test data transformation"""
        self.connector.connect()
        fetch_result = self.connector.fetch_data()
        transformed = self.connector.transform_data(fetch_result['data'])
        
        self.assertEqual(len(transformed), 2)
        self.assertIn('id', transformed[0])
        self.assertIn('source_type', transformed[0])
        self.assertTrue(self.connector.transform_called)
    
    def test_disconnect(self):
        """Test disconnect functionality"""
        self.connector.connect()
        self.assertEqual(self.connector.status, ConnectionStatus.CONNECTED)
        
        result = self.connector.disconnect()
        self.assertEqual(result['status'], 'success')
        self.assertEqual(self.connector.status, ConnectionStatus.DISCONNECTED)
    
    def test_health_status(self):
        """Test health status reporting"""
        self.connector.connect()
        health = self.connector.get_health_status()
        
        self.assertIn('connector_type', health)
        self.assertIn('status', health)
        self.assertIn('metrics', health)
        self.assertTrue(health['connected'])
    
    def test_success_rate_calculation(self):
        """Test success rate calculation"""
        self.connector.connect()
        
        # Successful requests
        self.connector.fetch_data()
        self.connector.fetch_data()
        
        self.assertEqual(self.connector._calculate_success_rate(), 100.0)
        
        # Add failed request
        self.connector._track_request(success=False)
        
        success_rate = self.connector._calculate_success_rate()
        self.assertLess(success_rate, 100.0)
        self.assertGreater(success_rate, 0.0)


# ============================================
# TEST CASES: CONNECTOR FACTORY
# ============================================

class TestConnectorFactory(unittest.TestCase):
    """Test connector factory functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.factory = ConnectorFactory()
        self.factory.register_connector_class(DataSourceType.SHAREPOINT, MockConnector)
        self.factory.register_connector_class(DataSourceType.JIRA, MockConnector)
    
    def tearDown(self):
        """Clean up after tests"""
        # Remove all connectors
        for connector_id in list(self.factory.connectors.keys()):
            self.factory.remove_connector(connector_id)
    
    def test_singleton_pattern(self):
        """Test factory implements singleton pattern"""
        factory1 = ConnectorFactory()
        factory2 = ConnectorFactory()
        self.assertIs(factory1, factory2)
    
    def test_register_connector_class(self):
        """Test registering connector classes"""
        # Already registered in setUp
        self.assertIn(DataSourceType.SHAREPOINT, self.factory.connector_classes)
        self.assertIn(DataSourceType.JIRA, self.factory.connector_classes)
    
    def test_create_connector(self):
        """Test creating connector instances"""
        connector = self.factory.create_connector(
            "test_sp",
            DataSourceType.SHAREPOINT,
            {"test_key": "value"}
        )
        
        self.assertIsInstance(connector, MockConnector)
        self.assertEqual(connector.connector_type, DataSourceType.SHAREPOINT)
        self.assertIn("test_sp", self.factory.connectors)
    
    def test_create_connector_unregistered_type(self):
        """Test creating connector for unregistered type"""
        with self.assertRaises(ValueError):
            self.factory.create_connector(
                "test_invalid",
                DataSourceType.GITHUB,
                {}
            )
    
    def test_get_connector(self):
        """Test retrieving connector by ID"""
        self.factory.create_connector(
            "test_connector",
            DataSourceType.SHAREPOINT,
            {}
        )
        
        connector = self.factory.get_connector("test_connector")
        self.assertIsNotNone(connector)
        self.assertEqual(connector.connector_type, DataSourceType.SHAREPOINT)
    
    def test_get_nonexistent_connector(self):
        """Test retrieving non-existent connector"""
        connector = self.factory.get_connector("nonexistent")
        self.assertIsNone(connector)
    
    def test_list_connectors(self):
        """Test listing all connectors"""
        self.factory.create_connector("sp1", DataSourceType.SHAREPOINT, {})
        self.factory.create_connector("jira1", DataSourceType.JIRA, {})
        
        connectors = self.factory.list_connectors()
        self.assertEqual(len(connectors), 2)
        
        connector_ids = [c['id'] for c in connectors]
        self.assertIn("sp1", connector_ids)
        self.assertIn("jira1", connector_ids)
    
    def test_remove_connector(self):
        """Test removing connector"""
        self.factory.create_connector("to_remove", DataSourceType.SHAREPOINT, {})
        self.assertIn("to_remove", self.factory.connectors)
        
        success = self.factory.remove_connector("to_remove")
        self.assertTrue(success)
        self.assertNotIn("to_remove", self.factory.connectors)
    
    def test_remove_nonexistent_connector(self):
        """Test removing non-existent connector"""
        success = self.factory.remove_connector("nonexistent")
        self.assertFalse(success)
    
    def test_health_summary(self):
        """Test getting health summary"""
        conn1 = self.factory.create_connector("conn1", DataSourceType.SHAREPOINT, {})
        conn2 = self.factory.create_connector("conn2", DataSourceType.JIRA, {})
        
        conn1.connect()  # Connect one
        
        summary = self.factory.get_health_summary()
        
        self.assertEqual(summary['total_connectors'], 2)
        self.assertEqual(summary['connected'], 1)
        self.assertIn('connectors', summary)


# ============================================
# TEST CASES: HEALTH CHECK SERVICE
# ============================================

class TestHealthCheckService(unittest.TestCase):
    """Test health check service functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.factory = ConnectorFactory()
        self.factory.register_connector_class(DataSourceType.SHAREPOINT, MockConnector)
        self.health_service = HealthCheckService(self.factory)
    
    def tearDown(self):
        """Clean up after tests"""
        for connector_id in list(self.factory.connectors.keys()):
            self.factory.remove_connector(connector_id)
    
    def test_check_connector_healthy(self):
        """Test checking healthy connector"""
        connector = self.factory.create_connector("test", DataSourceType.SHAREPOINT, {})
        connector.connect()
        
        result = self.health_service.check_connector("test")
        
        self.assertEqual(result['status'], 'healthy')
        self.assertIn('validation', result)
        self.assertIn('health', result)
    
    def test_check_connector_unhealthy(self):
        """Test checking unhealthy connector"""
        connector = self.factory.create_connector(
            "failing",
            DataSourceType.SHAREPOINT,
            {"should_fail": True}
        )
        
        result = self.health_service.check_connector("failing")
        self.assertIn(result['status'], ['unhealthy', 'error'])
    
    def test_check_nonexistent_connector(self):
        """Test checking non-existent connector"""
        result = self.health_service.check_connector("nonexistent")
        self.assertEqual(result['status'], 'not_found')
    
    def test_check_all_connectors(self):
        """Test checking all connectors"""
        self.factory.create_connector("conn1", DataSourceType.SHAREPOINT, {})
        self.factory.create_connector("conn2", DataSourceType.SHAREPOINT, {})
        
        result = self.health_service.check_all_connectors()
        
        self.assertEqual(result['total_checked'], 2)
        self.assertIn('healthy', result)
        self.assertIn('results', result)
    
    def test_get_connector_uptime(self):
        """Test getting connector uptime"""
        connector = self.factory.create_connector("test", DataSourceType.SHAREPOINT, {})
        connector.connect()
        
        uptime_info = self.health_service.get_connector_uptime("test")
        
        self.assertTrue(uptime_info['is_connected'])
        self.assertIn('uptime_seconds', uptime_info)
        self.assertIn('uptime_formatted', uptime_info)
    
    def test_diagnose_connector(self):
        """Test connector diagnosis"""
        connector = self.factory.create_connector("test", DataSourceType.SHAREPOINT, {})
        connector.connect()
        
        diagnosis = self.health_service.diagnose_connector("test")
        
        self.assertIn('health', diagnosis)
        self.assertIn('recent_operations', diagnosis)
        self.assertIn('recommendations', diagnosis)


# ============================================
# TEST CASES: RETRY DECORATOR
# ============================================

class TestRetryDecorator(unittest.TestCase):
    """Test retry decorator functionality"""
    
    def test_retry_success_first_attempt(self):
        """Test function succeeds on first attempt"""
        call_count = []
        
        @retry_with_backoff(max_attempts=3)
        def success_function():
            call_count.append(1)
            return "success"
        
        result = success_function()
        self.assertEqual(result, "success")
        self.assertEqual(len(call_count), 1)
    
    def test_retry_success_after_failures(self):
        """Test function succeeds after retries"""
        call_count = []
        
        @retry_with_backoff(max_attempts=3, initial_delay=0.1)
        def eventual_success():
            call_count.append(1)
            if len(call_count) < 2:
                raise ValueError("Temporary failure")
            return "success"
        
        result = eventual_success()
        self.assertEqual(result, "success")
        self.assertEqual(len(call_count), 2)
    
    def test_retry_max_attempts_exceeded(self):
        """Test function fails after max attempts"""
        call_count = []
        
        @retry_with_backoff(max_attempts=3, initial_delay=0.1)
        def always_fail():
            call_count.append(1)
            raise ValueError("Permanent failure")
        
        with self.assertRaises(ValueError):
            always_fail()
        
        self.assertEqual(len(call_count), 3)


# ============================================
# RUN TESTS
# ============================================

if __name__ == '__main__':
    unittest.main(verbosity=2)
