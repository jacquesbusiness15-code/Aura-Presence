"""
Unit tests for configuration manager
"""

import pytest
import json
import os
import tempfile

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from config_manager import ConfigManager


class TestConfigManager:
    """Test configuration loading, saving, and validation"""
    
    def test_default_config_loaded(self):
        """Test that defaults are loaded when no config file exists"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_file = f.name
        
        # Delete file to ensure it doesn't exist
        os.unlink(temp_file)
        
        try:
            manager = ConfigManager(temp_file)
            
            # Check some default values
            assert manager.get('dry_run') is True
            assert manager.get('sensitivity_x') == 1500
            assert manager.get('R_ext_threshold') == 0.55
            
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_save_and_load(self):
        """Test saving and loading configuration"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_file = f.name
        
        try:
            # Create manager and modify config
            manager1 = ConfigManager(temp_file)
            manager1.set('sensitivity_x', 2000)
            manager1.set('dry_run', False)
            manager1.save()
            
            # Load in new manager
            manager2 = ConfigManager(temp_file)
            
            # Check values persisted
            assert manager2.get('sensitivity_x') == 2000
            assert manager2.get('dry_run') is False
            
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_get_with_default(self):
        """Test get() with default value"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_file = f.name
        
        try:
            manager = ConfigManager(temp_file)
            
            # Existing key
            assert manager.get('sensitivity_x') == 1500
            
            # Non-existing key with default
            assert manager.get('nonexistent_key', 'default_value') == 'default_value'
            
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_update_multiple(self):
        """Test updating multiple values at once"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_file = f.name
        
        try:
            manager = ConfigManager(temp_file)
            
            updates = {
                'sensitivity_x': 2500,
                'sensitivity_y': 2500,
                'dry_run': False
            }
            manager.update(updates)
            
            assert manager.get('sensitivity_x') == 2500
            assert manager.get('sensitivity_y') == 2500
            assert manager.get('dry_run') is False
            
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_reset_to_defaults(self):
        """Test resetting configuration to defaults"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_file = f.name
        
        try:
            manager = ConfigManager(temp_file)
            
            # Modify config
            manager.set('sensitivity_x', 3000)
            manager.set('dry_run', False)
            
            # Reset
            manager.reset_to_defaults()
            
            # Check values are back to defaults
            assert manager.get('sensitivity_x') == 1500
            assert manager.get('dry_run') is True
            
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_validation_pass(self):
        """Test validation passes for valid config"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_file = f.name
        
        try:
            manager = ConfigManager(temp_file)
            
            is_valid, errors = manager.validate()
            
            assert is_valid is True
            assert len(errors) == 0
            
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_validation_fail_range(self):
        """Test validation fails for out-of-range values"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_file = f.name
        
        try:
            manager = ConfigManager(temp_file)
            
            # Set invalid value
            manager.set('sensitivity_x', 10000)  # Max is 5000
            
            is_valid, errors = manager.validate()
            
            assert is_valid is False
            assert len(errors) > 0
            
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_validation_fail_logical(self):
        """Test validation fails for logical inconsistencies"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_file = f.name
        
        try:
            manager = ConfigManager(temp_file)
            
            # Set curl threshold >= extension threshold (invalid)
            manager.set('R_curl_threshold', 0.60)
            manager.set('R_ext_threshold', 0.55)
            
            is_valid, errors = manager.validate()
            
            assert is_valid is False
            assert len(errors) > 0
            assert any('curl' in error.lower() and 'extension' in error.lower() for error in errors)
            
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_get_all(self):
        """Test getting entire configuration"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_file = f.name
        
        try:
            manager = ConfigManager(temp_file)
            config = manager.get_all()
            
            # Check it's a dict
            assert isinstance(config, dict)
            
            # Check some keys exist
            assert 'dry_run' in config
            assert 'sensitivity_x' in config
            assert 'R_ext_threshold' in config
            
            # Check it's a copy (modifications don't affect original)
            config['sensitivity_x'] = 9999
            assert manager.get('sensitivity_x') != 9999
            
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_load_corrupted_json(self):
        """Test loading corrupted JSON falls back to defaults"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_file = f.name
            f.write("{invalid json content")
        
        try:
            manager = ConfigManager(temp_file)
            
            # Should fall back to defaults
            assert manager.get('sensitivity_x') == 1500
            
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def test_merge_with_defaults(self):
        """Test that loading old config merges with new defaults"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            temp_file = f.name
            # Write old config with only one field
            json.dump({'sensitivity_x': 2000}, f)
        
        try:
            manager = ConfigManager(temp_file)
            
            # Old value preserved
            assert manager.get('sensitivity_x') == 2000
            
            # But all other defaults present
            assert manager.get('dry_run') is True
            assert manager.get('R_ext_threshold') == 0.55
            
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])



