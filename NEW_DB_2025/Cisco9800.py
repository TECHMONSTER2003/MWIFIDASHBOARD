import asyncio
from pysnmp.hlapi.v3arch.asyncio import *
snmp_data = 0
async def poll_snmp():
    # SNMP connection details
    community_name = ''  # Replace with your community string
    ip_address = ''  # Replace with the target device IP
    port = 161  # Default SNMP port
    oid = "1.3.6.1.4.1.9.9.513.1.3.35.0"
    result = await get_cmd(
        SnmpEngine(),
        CommunityData(community_name, mpModel=0),  # mpModel=0 for SNMPv1, mpModel=1 for SNMPv2c
        await UdpTransportTarget.create((ip_address, port)),  # Use .create() and await it
        ContextData(),
        ObjectType(ObjectIdentity(oid))
    )

    error_indication, error_status, error_index, var_binds = result

    if error_indication:
        print(f"{oid}: Error: {error_indication}")
        return None
    elif error_status:
        print(f"{oid}: Error: {error_status.prettyPrint()} at {error_index}")
        return None
    else:
        for var_bind in var_binds:
            print(f"{var_bind[0]}: {var_bind[1]}")
            return var_bind[1]
 
# Run the asyncio event loop
def get_snmpdata():
    return asyncio.run(poll_snmp())
    




