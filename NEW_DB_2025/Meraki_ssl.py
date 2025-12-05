import meraki
import json
from collections import defaultdict
from datetime import datetime


def fetch_meraki_device_status(api_key, output_json):
    try:
        # Initialize Meraki Dashboard API
        dashboard = meraki.DashboardAPI(api_key, suppress_logging = True)

        # Get org ID dynamically (you said you have only one org)
        orgs = dashboard.organizations.getOrganizations()
        if not orgs:
            print("No organizations found for this API key.")
            return
        
        organization_id = orgs[0]['id']

        # Fetch device statuses
        response = dashboard.organizations.getOrganizationDevicesStatuses(
            organization_id,
            total_pages='all'
        )

        # Save response to JSON
        try:
            with open(output_json, 'w') as f:
                json.dump(response, f, indent=4)
            #print(f"Response successfully saved to {output_json}")
        except Exception as e:
            print(f"Failed to save JSON: {e}")
            return

        
    except Exception as e:
        print(f"Unexpected Error: {e}")




