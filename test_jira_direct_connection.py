"""
Direct Jira API Connection Test Script
Tests live connection to your Jira board
"""

import requests
import json

# ============================================
# CONFIGURATION - UPDATE THESE VALUES
# ============================================

# Your Jira instance URL (no trailing slash)
JIRA_URL = "https://yourcompany.atlassian.net"  # UPDATE THIS!

# Your Jira email
EMAIL = "your.email@company.com"  # UPDATE THIS!

# Your Jira API token (generate from: https://id.atlassian.com/manage-profile/security/api-tokens)
API_TOKEN = "YOUR_API_TOKEN_HERE"  # UPDATE THIS!

# Backend URL
BACKEND_URL = "http://localhost:8000"

# ============================================

def print_section(title):
    """Print a formatted section header"""
    print("\n" + "="*70)
    print(f" {title}")
    print("="*70)

def test_backend_health():
    """Test if backend server is running"""
    print_section("1. Testing Backend Server")
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Backend server is running")
            return True
        else:
            print(f"❌ Backend returned status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Cannot connect to backend")
        print(f"   Make sure backend_server.py is running")
        print(f"   Error: {str(e)}")
        return False

def test_jira_connection():
    """Test connection to Jira"""
    print_section("2. Testing Jira Connection")
    
    config = {
        "jira_url": JIRA_URL,
        "email": EMAIL,
        "api_token": API_TOKEN
    }
    
    try:
        response = requests.post(
            f"{BACKEND_URL}/api/jira/test-connection",
            json=config,
            timeout=30
        )
        
        result = response.json()
        
        if result.get("status") == "success":
            print("✅ Successfully connected to Jira!")
            print(f"   User: {result.get('user', 'Unknown')}")
            print(f"   Email: {result.get('email', 'Unknown')}")
            print(f"   Account ID: {result.get('account_id', 'N/A')}")
            return True
        else:
            print("❌ Connection failed")
            print(f"   Message: {result.get('message')}")
            print(f"   Details: {result.get('details', 'No details')}")
            
            # Provide helpful error messages
            if "401" in str(result) or "Authentication" in str(result):
                print("\n💡 TROUBLESHOOTING:")
                print("   1. Check your EMAIL is correct")
                print("   2. Generate a new API token:")
                print("      https://id.atlassian.com/manage-profile/security/api-tokens")
                print("   3. Make sure there are no spaces in the API token")
            
            return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def configure_jira():
    """Configure Jira connection"""
    print_section("3. Configuring Jira Connection")
    
    config = {
        "jira_url": JIRA_URL,
        "email": EMAIL,
        "api_token": API_TOKEN,
        "connection_name": "jira_direct"
    }
    
    try:
        response = requests.post(
            f"{BACKEND_URL}/api/jira/configure",
            json=config,
            timeout=30
        )
        
        result = response.json()
        
        if result.get("status") == "success":
            print("✅ Jira connection configured successfully")
            print(f"   Connection name: {result.get('connection_name')}")
            return True
        else:
            print("❌ Configuration failed")
            print(f"   Message: {result.get('message')}")
            return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def get_projects():
    """Get all Jira projects"""
    print_section("4. Fetching Jira Projects")
    
    try:
        response = requests.get(
            f"{BACKEND_URL}/api/jira/projects",
            params={"connection_name": "jira_direct"},
            timeout=30
        )
        
        result = response.json()
        
        if result.get("status") == "success":
            projects = result.get("projects", [])
            print(f"✅ Found {len(projects)} projects")
            
            if projects:
                print("\n   Projects:")
                for i, project in enumerate(projects[:10], 1):
                    print(f"   {i}. {project['key']} - {project['name']}")
                    print(f"      Lead: {project.get('lead', 'Unknown')}")
                
                if len(projects) > 10:
                    print(f"   ... and {len(projects) - 10} more")
            
            return projects
        else:
            print("❌ Failed to get projects")
            return []
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return []

def get_issues(project_key=None):
    """Get Jira issues"""
    print_section(f"5. Fetching Jira Issues{f' from {project_key}' if project_key else ''}")
    
    params = {
        "connection_name": "jira_direct",
        "max_results": 20
    }
    
    if project_key:
        params["project_key"] = project_key
    
    try:
        response = requests.get(
            f"{BACKEND_URL}/api/jira/issues",
            params=params,
            timeout=30
        )
        
        result = response.json()
        
        if result.get("status") == "success":
            issues = result.get("issues", [])
            total = result.get("total", 0)
            
            print(f"✅ Found {total} total issues (showing {len(issues)})")
            
            if issues:
                print("\n   Recent Issues:")
                for i, issue in enumerate(issues[:10], 1):
                    print(f"\n   {i}. {issue['key']}: {issue['summary']}")
                    print(f"      Status: {issue['status']} | Type: {issue['issue_type']}")
                    print(f"      Assignee: {issue.get('assignee', 'Unassigned')}")
                    print(f"      URL: {issue.get('url', 'N/A')}")
                
                # Check if Project1 issues are there
                project1_issues = [i for i in issues if i['key'].startswith('KAN-')]
                if project1_issues:
                    print(f"\n   🎯 Found {len(project1_issues)} Project1 (KAN-*) issues!")
                    for issue in project1_issues[:5]:
                        print(f"      - {issue['key']}: {issue['summary']}")
            
            return issues
        else:
            print("❌ Failed to get issues")
            print(f"   Message: {result.get('message', 'Unknown error')}")
            return []
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return []

def check_configuration():
    """Check if configuration is valid"""
    print_section("Configuration Check")
    
    issues = []
    
    if JIRA_URL == "https://yourcompany.atlassian.net":
        issues.append("❌ JIRA_URL not configured (line 11)")
    
    if EMAIL == "your.email@company.com":
        issues.append("❌ EMAIL not configured (line 14)")
    
    if API_TOKEN == "YOUR_API_TOKEN_HERE":
        issues.append("❌ API_TOKEN not configured (line 17)")
    
    if issues:
        print("\n⚠️  Configuration incomplete:")
        for issue in issues:
            print(f"   {issue}")
        print("\n📋 To fix this:")
        print("   1. Open test_jira_direct_connection.py in your editor")
        print("   2. Update lines 11, 14, and 17 with your Jira details")
        print("   3. Save and run again")
        return False
    else:
        print("✅ Configuration looks good!")
        print(f"   Jira URL: {JIRA_URL}")
        print(f"   Email: {EMAIL}")
        print(f"   API Token: {'*' * len(API_TOKEN)}")
        return True

def main():
    """Run all tests"""
    print("\n")
    print("╔" + "="*68 + "╗")
    print("║" + " "*15 + "DIRECT JIRA API CONNECTION TEST" + " "*22 + "║")
    print("╚" + "="*68 + "╝")
    
    # Check configuration
    if not check_configuration():
        print("\n⚠️  Please configure the script first!\n")
        return
    
    results = []
    
    # Run tests
    results.append(test_backend_health())
    
    if results[0]:
        results.append(test_jira_connection())
        
        if results[1]:
            results.append(configure_jira())
            projects = get_projects()
            
            # Try to get issues from Project1 if it exists
            project_key = None
            if projects:
                # Look for Project1 or KAN project
                project1 = next((p for p in projects if p['key'] in ['KAN', 'PROJECT1', 'PROJ']), None)
                if project1:
                    project_key = project1['key']
                    print(f"\n   🎯 Found your project: {project_key}")
            
            issues = get_issues(project_key)
            
            # Print summary
            print_section("SUMMARY")
            if all(results):
                print("\n✅ All tests passed!")
                print("\n🎉 Your Jira is now connected!")
                print("\nNext steps:")
                print("   1. Go to your RAG TestGen UI")
                print("   2. Configure Jira source using 'Direct API' mode")
                print("   3. Your live Jira issues will appear automatically")
                
                if issues:
                    print(f"\n📊 You have {len(issues)} issues ready to use for testing!")
            else:
                print("\n❌ Some tests failed. Please fix the issues above and try again.")
        else:
            print("\n⚠️  Connection test failed. Please check your credentials.")
    else:  
        print("\n⚠️  Backend server not available. Start it with:")
        print("     python backend_server.py")

if __name__ == "__main__":
    main()
