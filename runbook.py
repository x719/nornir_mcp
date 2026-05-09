from nornir import InitNornir
from nornir_netmiko import netmiko_send_command,netmiko_send_config,netmiko_save_config
from fastmcp import FastMCP
import json
import tempfile  
import logging
import os


#configure logging
LOG_DIR = "logs"
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(LOG_DIR, "mcp_server.log"), encoding='utf-8'), 
        logging.StreamHandler()
        ]
)

logger = logging.getLogger("nornir_mcp")


# create FastMCP instance
mcp = FastMCP("nornir-mcp-server")

@mcp.tool()
async def run_nornir_task(
    operation_type: str = "send_command",
    command: str = None,
    config_commands: list[str] = None,
    name: str = None,
    hostname: str = None,
    platform: str = None,
    username: str = None,
    password: str = None,
    port: int = 22
) -> str:
    """
    Run Nornir tasks on a network device. Supports operational commands, 
    configuration changes, and saving configuration.

    Parameters:
    - operation_type: The type of task to perform. 
                      'send_command' (default): Run 'show' commands to check status/config;
                      'send_config': Apply configuration changes to the device;
                      'save_config': Save running-config to startup-config (write memory).
    - command: The CLI command to execute (required for 'send_command').
    - config_commands: A list of configuration strings (required for 'send_config').
    - name: Internal identifier for the device (optional, defaults to "network_device").
    - hostname: Target device IP address or FQDN (required).
    - platform: Netmiko-compatible platform string (e.g., 'cisco_ios', 'huawei', 'hp_comware') (required).
    - username: SSH username (required).
    - password: SSH password (required).
    - port: SSH port number (defaults to 22).
    """

    
    try:
        # 1. sure device name, if not provided, use "network_device" as default
        device_name = name or "network_device"
        
        # 2. use temporary directory to store inventory files for Nornir
        with tempfile.TemporaryDirectory() as tmpdir:
            # 2.1 creat joson format host file with provided device data
            host_data = {
                device_name: {
                    "hostname": hostname,
                    "platform": platform,
                    "username": username,
                    "password": password,
                    "port": port
                }
            }
            
            # write host data to hosts.json
            hosts_file = os.path.join(tmpdir, 'hosts.json')
            with open(hosts_file, 'w', encoding='utf-8') as f:
                json.dump(host_data, f, ensure_ascii=False, indent=2)
            
            # 2.2 create empty groups and defaults files (JSON format)
            groups_file = os.path.join(tmpdir, 'groups.json')
            defaults_file = os.path.join(tmpdir, 'defaults.json')
            
            with open(groups_file, 'w') as f:
                json.dump({}, f)
            with open(defaults_file, 'w') as f:
                json.dump({}, f)
            
            # 3. init Nornir with SimpleInventory plugin and the created inventory files
            nr = InitNornir(
                runner={
                    "plugin": "threaded",
                    "options": {
                        "num_workers": 1,
                    },
                },
                inventory={
                    "plugin": "SimpleInventory",
                    "options": {
                        "host_file": hosts_file,
                        "group_file": groups_file,
                        "defaults_file": defaults_file
                    }
                },
                logging={"enabled": False}
            )
            
            print(f"🔧 Task:{operation_type} on {device_name} ({hostname})")
            
            # 4. run the nornir task
            if operation_type == "send_command":
                if not command: return "❌ Error: 'command' is required for send_command"
                result = nr.run(task=netmiko_send_command, command_string=command)

            elif operation_type == "send_config":
                if not config_commands: return "❌ Error: 'config_commands' list is required for send_config"
                result = nr.run(task=netmiko_send_config, config_commands=config_commands)

            elif operation_type == "save_config":
                if platform == "huawei":
                    # Huawei devices require confirmation to save config, so we set confirm=True and confirm_response="y"
                    result = nr.run(
                        task=netmiko_save_config, 
                        confirm=True, 
                        confirm_response="y" 
                        )
                    
                else:
                    # For other platforms, just run save_config without confirmation
                    result = nr.run(task=netmiko_save_config)

            else:
                return f"❌ Error: Unsupported operation_type '{operation_type}'. Use 'send_command', 'send_config', or 'save_config'."
            


            
            # 5. check the result and return output or error message
            if device_name in result:
                if result[device_name].failed:
                    error = result[device_name][0].exception
                    return f"❌ {device_name} failed: {error}"
                else:
                    return f"✅ {device_name} success:\n{result[device_name][0].result}"
            else:
                return f"⚠️ Warning: No result for device {device_name}"
            
    except Exception as e:
        return f"❌ System error: {type(e).__name__}: {str(e)}"

if __name__ == "__main__":
    print("Nornir MCP Server listening on http://0.0.0.0:8000 ...")
    mcp.run(transport="http", host="0.0.0.0", port=8000)