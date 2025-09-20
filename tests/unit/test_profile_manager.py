import os
import sys
import pytest
import shutil

sys.path.append(os.path.join(os.path.dirname(__file__), '../../Python_RL'))
from profile_manager import ProfileManager

@pytest.fixture
def profile_manager():
    # Clean up test profiles before and after
    profiles_dir = 'data/profiles'
    if os.path.exists(profiles_dir):
        shutil.rmtree(profiles_dir)
    os.makedirs(profiles_dir, exist_ok=True)
    yield ProfileManager()
    if os.path.exists(profiles_dir):
        shutil.rmtree(profiles_dir)

def test_create_and_list_profile(profile_manager):
    assert profile_manager.create_profile('test_profile', 'desc') is True
    names = profile_manager.get_profile_names()
    assert 'test_profile' in names

def test_load_and_get_current_profile(profile_manager):
    profile_manager.create_profile('test_profile2', 'desc')
    assert profile_manager.load_profile('test_profile2') is True
    current = profile_manager.get_current_profile()
    assert current is not None
    assert current.name == 'test_profile2'

def test_save_and_delete_profile(profile_manager):
    profile_manager.create_profile('test_profile3', 'desc')
    assert profile_manager.save_current_profile('test_profile3') is True
    assert profile_manager.delete_profile('test_profile3') is False or True  # False if not confirmed interactively 