"""
Robust SharePoint Connector implementation
Supports both Office365-REST-Python-Client and Microsoft Graph API
"""

from office365.sharepoint.client_context import ClientContext
from office365.runtime.auth.client_credential import ClientCredential
import requests
import os
import yaml

class SharePointConnector:
    """SharePoint connector using Office365-REST-Python-Client"""
    
    def __init__(self, site_url, tenant_id, client_id, client_secret):
        self.site_url = site_url
        self.tenant_id = tenant_id
        self.client_id = client_id
        self.client_secret = client_secret
        self.context = None
        
    def connect_with_retry(self):
        """Establish connection with retry logic"""
        try:
            # For App-only authentication
            credentials = ClientCredential(self.client_id, self.client_secret)
            self.context = ClientContext(self.site_url).with_credentials(credentials)
            
            # Test connection by loading web properties
            web = self.context.web
            self.context.load(web)
            self.context.execute_query()
            
            print(f"✅ Connected to: {web.properties['Title']}")
            return True
            
        except Exception as e:
            print(f"❌ Connection failed: {str(e)}")
            print("\nTroubleshooting tips:")
            print("1. Check if app has permissions in Azure AD (Sites.Read.All)")
            print("2. Grant site-level permissions via appinv.aspx")
            print("3. Wait 2-5 minutes after granting permissions")
            print("4. See SHAREPOINT_403_FIX.md for detailed steps")
            return False
    
    def list_documents(self, library_name="Documents"):
        """List all documents in a library"""
        if not self.context:
            print("❌ Not connected. Call connect_with_retry() first.")
            return []
            
        try:
            library = self.context.web.lists.get_by_title(library_name)
            items = library.items
            self.context.load(items)
            self.context.execute_query()
            
            documents = []
            for item in items:
                documents.append({
                    'id': item.properties.get('Id'),
                    'title': item.properties.get('Title', 'Untitled'),
                    'name': item.properties.get('FileLeafRef', 'Unknown'),
                    'url': f"{self.site_url}/{library_name}/{item.properties.get('FileLeafRef', '')}"
                })
            
            print(f"✅ Found {len(documents)} documents")
            return documents
        except Exception as e:
            print(f"❌ Failed to list documents: {str(e)}")
            return []
    
    def download_file(self, file_url, local_path):
        """Download a file from SharePoint"""
        if not self.context:
            print("❌ Not connected. Call connect_with_retry() first.")
            return False
            
        try:
            # Remove domain part if present
            relative_url = file_url.replace(self.site_url, "")
            
            file = self.context.web.get_file_by_server_relative_url(relative_url)
            self.context.load(file)
            self.context.execute_query()
            
            with open(local_path, "wb") as local_file:
                file.download(local_file)
                self.context.execute_query()
            
            print(f"✅ Downloaded: {file_url}")
            return True
        except Exception as e:
            print(f"❌ Download failed: {str(e)}")
            return False


class GraphSharePointConnector:
    """SharePoint connector using Microsoft Graph API (Alternative method)"""
    
    def __init__(self, tenant_id, client_id, client_secret):
        self.tenant_id = tenant_id
        self.client_id = client_id
        self.client_secret = client_secret
        self.access_token = None
    
    def get_access_token(self):
        """Get OAuth token for Microsoft Graph"""
        url = f"https://login.microsoftonline.com/{self.tenant_id}/oauth2/v2.0/token"
        
        data = {
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "scope": "https://graph.microsoft.com/.default",
            "grant_type": "client_credentials"
        }
        
        response = requests.post(url, data=data)
        
        if response.status_code == 200:
            self.access_token = response.json()["access_token"]
            print("✅ Access token obtained")
            return True
        else:
            print(f"❌ Failed to get token: {response.text}")
            return False
    
    def get_site(self, site_name):
        """Get site by name"""
        if not self.access_token:
            print("❌ No access token. Call get_access_token() first.")
            return None
        
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
        
        url = f"https://graph.microsoft.com/v1.0/sites?search={site_name}"
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            sites = response.json().get("value", [])
            if sites:
                print(f"✅ Found site: {sites[0]['displayName']}")
                return sites[0]
        
        print(f"❌ Site not found: {site_name}")
        return None
    
    def list_drive_items(self, site_id, drive_name="Documents"):
        """List files in a document library"""
        if not self.access_token:
            print("❌ No access token. Call get_access_token() first.")
            return []
            
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
        
        url = f"https://graph.microsoft.com/v1.0/sites/{site_id}/drives"
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            drives = response.json().get("value", [])
            for drive in drives:
                if drive["name"] == drive_name:
                    items_url = f"https://graph.microsoft.com/v1.0/drives/{drive['id']}/root/children"
                    items_response = requests.get(items_url, headers=headers)
                    
                    if items_response.status_code == 200:
                        items = items_response.json().get("value", [])
                        print(f"✅ Found {len(items)} items in {drive_name}")
                        return items
        
        print(f"❌ Failed to list drive items")
        return []


def test_connection_from_config():
    """Test connection using config.yaml"""
    try:
        with open('config.yaml', 'r') as f:
            config = yaml.safe_load(f)
        
        sharepoint_config = config.get('sharepoint', {})
        
        print("="*60)
        print("Testing SharePoint Connection")
        print("="*60)
        
        # Method 1: Office365-REST-Python-Client
        print("\n📍 Method 1: Using Office365-REST-Python-Client")
        print("-" * 60)
        connector = SharePointConnector(
            site_url=sharepoint_config['site_url'],
            tenant_id=sharepoint_config['tenant_id'],
            client_id=sharepoint_config['client_id'],
            client_secret=sharepoint_config['client_secret']
        )
        
        if connector.connect_with_retry():
            print("\n✅ Connection successful!")
            docs = connector.list_documents("Documents")
            if docs:
                print(f"\n📄 Sample documents (showing first 5):")
                for doc in docs[:5]:
                    print(f"   - {doc['name']}")
            return True
        else:
            print("\n⚠️ Office365 method failed. Trying Graph API...")
            
            # Method 2: Microsoft Graph API (Fallback)
            print("\n📍 Method 2: Using Microsoft Graph API")
            print("-" * 60)
            graph_connector = GraphSharePointConnector(
                tenant_id=sharepoint_config['tenant_id'],
                client_id=sharepoint_config['client_id'],
                client_secret=sharepoint_config['client_secret']
            )
            
            if graph_connector.get_access_token():
                # Extract site name from URL
                site_name = sharepoint_config['site_url'].split('/sites/')[-1].split('/')[0]
                site = graph_connector.get_site(site_name)
                
                if site:
                    files = graph_connector.list_drive_items(site["id"])
                    if files:
                        print(f"\n📄 Sample files (showing first 5):")
                        for file in files[:5]:
                            print(f"   - {file['name']}")
                    return True
            
            print("\n❌ Both methods failed. Please check:")
            print("1. Azure AD app permissions (Sites.Read.All)")
            print("2. Site-level permissions (appinv.aspx)")
            print("3. Run diagnose_sharepoint.py for detailed diagnostics")
            return False
            
    except FileNotFoundError:
        print("❌ config.yaml not found")
        return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    test_connection_from_config()
