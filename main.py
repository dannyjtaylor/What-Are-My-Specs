import platform
import psutil
import wmi
import tkinter as tk
from tkinter import scrolledtext
import subprocess

def get_cpu_info():
    """Get detailed CPU information"""
    try:
        cpu_info = {
            'Processor': platform.processor(),
            'Physical Cores': psutil.cpu_count(logical=False),
            'Total Cores': psutil.cpu_count(logical=True),
            'CPU Frequency': f"{psutil.cpu_freq().current:.2f} MHz" if psutil.cpu_freq() else "N/A",
        }
        
        # Get CPU name from WMI
        try:
            c = wmi.WMI()
            for processor in c.Win32_Processor():
                cpu_info['CPU Name'] = processor.Name.strip()
                cpu_info['CPU Manufacturer'] = processor.Manufacturer
                break
        except:
            pass
            
        return cpu_info
    except Exception as e:
        return {'Error': f"Could not get CPU info: {str(e)}"}

def get_motherboard_info():
    """Get motherboard information"""
    try:
        c = wmi.WMI()
        motherboard_info = {}
        
        for board in c.Win32_BaseBoard():
            motherboard_info['Manufacturer'] = board.Manufacturer or "Unknown"
            motherboard_info['Product'] = board.Product or "Unknown"
            motherboard_info['Version'] = board.Version or "Unknown"
            motherboard_info['Serial Number'] = board.SerialNumber or "Unknown"
            break
            
        return motherboard_info
    except Exception as e:
        return {'Error': f"Could not get motherboard info: {str(e)}"}

def get_ram_info():
    """Get RAM information"""
    try:
        ram = psutil.virtual_memory()
        
        # Get total RAM from WMI for more accurate info
        total_ram_gb = ram.total / (1024**3)
        available_ram_gb = ram.available / (1024**3)
        used_ram_gb = ram.used / (1024**3)
        
        ram_info = {
            'Total RAM': f"{total_ram_gb:.2f} GB",
            'Available RAM': f"{available_ram_gb:.2f} GB",
            'Used RAM': f"{used_ram_gb:.2f} GB",
            'RAM Usage': f"{ram.percent}%"
        }
        
        # Try to get RAM modules info
        try:
            c = wmi.WMI()
            ram_modules = []
            for module in c.Win32_PhysicalMemory():
                size_gb = int(module.Capacity) / (1024**3)
                ram_modules.append({
                    'Capacity': f"{size_gb:.2f} GB",
                    'Speed': f"{module.Speed} MHz" if module.Speed else "Unknown",
                    'Manufacturer': module.Manufacturer or "Unknown",
                    'Part Number': module.PartNumber or "Unknown"
                })
            if ram_modules:
                ram_info['RAM Modules'] = ram_modules
        except:
            pass
            
        return ram_info
    except Exception as e:
        return {'Error': f"Could not get RAM info: {str(e)}"}

def get_nvidia_vram(gpu_name):
    """Try to get VRAM from nvidia-smi for NVIDIA GPUs"""
    try:
        # Check if this is an NVIDIA GPU
        if 'nvidia' not in gpu_name.lower():
            return None
            
        # Try to get VRAM from nvidia-smi
        result = subprocess.run(['nvidia-smi', '--query-gpu=name,memory.total', '--format=csv,noheader,nounits'], 
                              capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            for line in lines:
                if gpu_name.lower() in line.lower() or any(word in line.lower() for word in gpu_name.lower().split() if len(word) > 3):
                    parts = line.split(',')
                    if len(parts) >= 2:
                        try:
                            vram_mb = int(parts[1].strip())
                            vram_gb = vram_mb / 1024
                            return vram_gb
                        except:
                            pass
    except:
        pass
    return None

def get_gpu_info():
    """Get GPU information including VRAM"""
    gpus = []
    
    try:
        c = wmi.WMI()
        for gpu in c.Win32_VideoController():
            gpu_name = gpu.Name or "Unknown"
            gpu_info = {
                'Name': gpu_name,
                'Driver Version': gpu.DriverVersion or "Unknown",
                'Driver Date': gpu.DriverDate or "Unknown",
            }
            
            # Get VRAM - try multiple methods for accuracy
            vram_gb = None
            
            # Method 1: Try nvidia-smi for NVIDIA GPUs (most accurate)
            if 'nvidia' in gpu_name.lower():
                vram_gb = get_nvidia_vram(gpu_name)
            
            # Method 2: AdapterRAM from Win32_VideoController
            if not vram_gb and gpu.AdapterRAM and gpu.AdapterRAM > 0:
                vram_bytes = int(gpu.AdapterRAM)
                vram_gb_temp = vram_bytes / (1024**3)
                
                # Filter out unrealistic values (sometimes shows system RAM)
                # Most modern GPUs have between 2GB and 48GB VRAM
                if 0.5 <= vram_gb_temp <= 48:
                    vram_gb = vram_gb_temp
                elif vram_gb_temp > 0:
                    # Very large values might be shared memory
                    gpu_info['Video Memory (Shared)'] = f"{vram_gb_temp:.2f} GB"
            
            # Add VRAM info if found
            if vram_gb:
                gpu_info['VRAM (Dedicated)'] = f"{vram_gb:.2f} GB"
            elif 'VRAM (Dedicated)' not in gpu_info and 'Video Memory (Shared)' not in gpu_info:
                gpu_info['VRAM'] = "Unknown - Unable to detect"
            
            # Get additional GPU properties
            try:
                if hasattr(gpu, 'CurrentHorizontalResolution') and gpu.CurrentHorizontalResolution:
                    gpu_info['Current Resolution'] = f"{gpu.CurrentHorizontalResolution}x{gpu.CurrentVerticalResolution}"
                
                if hasattr(gpu, 'AdapterDACType') and gpu.AdapterDACType:
                    gpu_info['Adapter Type'] = gpu.AdapterDACType
                
                if hasattr(gpu, 'VideoModeDescription') and gpu.VideoModeDescription:
                    gpu_info['Video Mode'] = gpu.VideoModeDescription
                    
                if hasattr(gpu, 'Status') and gpu.Status:
                    gpu_info['Status'] = gpu.Status
                    
            except:
                pass
                
            gpus.append(gpu_info)
            
    except Exception as e:
        gpus.append({'Error': f"Could not get GPU info: {str(e)}"})
    
    # If no GPUs found, try alternative method
    if not gpus:
        try:
            c = wmi.WMI()
            video_controllers = c.Win32_VideoController()
            if not list(video_controllers):
                gpus.append({'Info': 'No GPUs detected'})
        except:
            gpus.append({'Info': 'No GPUs detected'})
    
    return gpus if gpus else [{'Info': 'No GPUs detected'}]

def get_connected_devices():
    """Get connected USB devices and other peripherals (excluding audio devices which are handled separately)"""
    devices = []
    try:
        c = wmi.WMI()
        seen_devices = set()
        
        for usb in c.Win32_USBControllerDevice():
            try:
                device = c.query(f"SELECT * FROM Win32_PnPEntity WHERE DeviceID='{usb.Dependent}'")
                if device:
                    for d in device:
                        if d.Description:
                            desc_lower = d.Description.lower()
                            # Skip audio devices as they're handled separately
                            if not any(keyword in desc_lower for keyword in 
                                      ['audio', 'sound', 'microphone', 'mic', 'headset', 'headphone', 'speaker']):
                                device_id = d.Description or ""
                                if device_id not in seen_devices:
                                    seen_devices.add(device_id)
                                    devices.append({
                                        'Description': d.Description,
                                        'Manufacturer': d.Manufacturer or "Unknown",
                                        'Status': d.Status or "Unknown"
                                    })
            except:
                continue
    except Exception as e:
        devices.append({'Error': f"Could not get connected devices: {str(e)}"})
    
    return devices if devices else [{'Info': 'No additional connected devices detected'}]

def get_storage_info():
    """Get storage device information"""
    storage = []
    try:
        c = wmi.WMI()
        for disk in c.Win32_DiskDrive():
            size_gb = int(disk.Size) / (1024**3) if disk.Size else 0
            storage.append({
                'Model': disk.Model or "Unknown",
                'Size': f"{size_gb:.2f} GB",
                'Interface': disk.InterfaceType or "Unknown",
                'Serial Number': disk.SerialNumber or "Unknown"
            })
    except Exception as e:
        storage.append({'Error': f"Could not get storage info: {str(e)}"})
    
    return storage if storage else [{'Info': 'No storage devices detected'}]

def get_psu_info():
    """Get Power Supply Unit information"""
    try:
        c = wmi.WMI()
        psu_info = {}
        
        # Try to get PSU info from Win32_SystemEnclosure or Win32_PowerSupply
        try:
            for psu in c.Win32_PowerSupply():
                if hasattr(psu, 'Name') and psu.Name:
                    psu_info['Name'] = psu.Name
                if hasattr(psu, 'Manufacturer') and psu.Manufacturer:
                    psu_info['Manufacturer'] = psu.Manufacturer
                if hasattr(psu, 'MaxPowerOutput') and psu.MaxPowerOutput:
                    psu_info['Max Power Output'] = f"{psu.MaxPowerOutput} W"
                break
        except:
            pass
        
        # If no PSU info found, try alternative method
        if not psu_info:
            try:
                # Sometimes PSU info is in the system enclosure
                for enclosure in c.Win32_SystemEnclosure():
                    if hasattr(enclosure, 'Tag') and enclosure.Tag:
                        # Tag might contain PSU info
                        pass
            except:
                pass
        
        if not psu_info:
            psu_info['Status'] = "Not detectable via WMI - may require BIOS access or physical inspection"
            
        return psu_info
    except Exception as e:
        return {'Error': f"Could not get PSU info: {str(e)}"}

def get_cooler_info():
    """Get CPU cooler and fan information"""
    try:
        c = wmi.WMI()
        cooler_info = {}
        fans = []
        
        # Try to get fan/cooler information
        try:
            for fan in c.Win32_Fan():
                fan_data = {
                    'Description': fan.Description or "Unknown",
                    'Status': fan.Status or "Unknown",
                }
                if hasattr(fan, 'DesiredSpeed') and fan.DesiredSpeed:
                    fan_data['Desired Speed'] = f"{fan.DesiredSpeed} RPM"
                fans.append(fan_data)
        except:
            pass
        
        # Try to get temperature probe info which might indicate cooler
        try:
            temp_probes = []
            for probe in c.Win32_TemperatureProbe():
                if probe.Description:
                    temp_probes.append({
                        'Description': probe.Description,
                        'Status': probe.Status or "Unknown"
                    })
            if temp_probes:
                cooler_info['Temperature Probes'] = temp_probes
        except:
            pass
        
        if fans:
            cooler_info['Fans'] = fans
            cooler_info['Fan Count'] = len(fans)
        else:
            cooler_info['Status'] = "No fan information available via WMI"
            cooler_info['Note'] = "Physical inspection or BIOS may be needed for cooler details"
        
        return cooler_info
    except Exception as e:
        return {'Error': f"Could not get cooler info: {str(e)}"}

def get_pcie_slots_info():
    """Get PCIe slots information"""
    try:
        c = wmi.WMI()
        pcie_info = {}
        slots = []
        
        # Get all PCI slots (includes PCIe)
        try:
            for slot in c.Win32_SystemSlot():
                slot_data = {
                    'Description': slot.Description or "Unknown",
                    'Slot Designation': slot.SlotDesignation or "Unknown",
                }
                
                # Determine slot type
                slot_type = "Unknown"
                if hasattr(slot, 'BusNumber'):
                    slot_data['Bus Number'] = slot.BusNumber
                if hasattr(slot, 'CurrentUsage'):
                    slot_data['Current Usage'] = slot.CurrentUsage or "Unknown"
                    if slot.CurrentUsage == 3:  # 3 = In use
                        slot_data['Status'] = "In Use"
                    elif slot.CurrentUsage == 4:  # 4 = Available
                        slot_data['Status'] = "Available"
                
                # Check if it's PCIe
                if 'pci express' in slot.Description.lower() or 'pcie' in slot.Description.lower():
                    slot_data['Type'] = "PCIe"
                elif 'pci' in slot.Description.lower():
                    slot_data['Type'] = "PCI"
                else:
                    slot_data['Type'] = "Unknown"
                
                slots.append(slot_data)
        except Exception as e:
            pass
        
        # Count PCIe slots specifically
        pcie_count = sum(1 for slot in slots if slot.get('Type') == 'PCIe')
        pcie_in_use = sum(1 for slot in slots if slot.get('Type') == 'PCIe' and slot.get('Status') == 'In Use')
        pcie_available = sum(1 for slot in slots if slot.get('Type') == 'PCIe' and slot.get('Status') == 'Available')
        
        pcie_info['Total PCIe Slots'] = pcie_count
        pcie_info['PCIe Slots In Use'] = pcie_in_use
        pcie_info['PCIe Slots Available'] = pcie_available
        pcie_info['Total PCI Slots'] = len(slots)
        
        if slots:
            pcie_info['Slot Details'] = slots
        
        if not pcie_info.get('Total PCIe Slots'):
            pcie_info['Status'] = "No PCIe slot information detected"
        
        return pcie_info
    except Exception as e:
        return {'Error': f"Could not get PCIe slots info: {str(e)}"}

def get_usb_ports_info():
    """Get USB ports information (count and types)"""
    try:
        c = wmi.WMI()
        usb_info = {}
        ports = []
        port_counts = {
            'USB 2.0': 0,
            'USB 3.0': 0,
            'USB 3.1': 0,
            'USB 3.2': 0,
            'USB-C': 0,
            'Unknown': 0
        }
        
        # Get USB controllers and hubs
        try:
            for controller in c.Win32_USBController():
                controller_data = {
                    'Description': controller.Description or "Unknown",
                    'Manufacturer': controller.Manufacturer or "Unknown",
                    'Status': controller.Status or "Unknown"
                }
                
                desc = controller.Description.lower() if controller.Description else ""
                
                # Determine USB version
                if 'usb 3.2' in desc or 'usb3.2' in desc:
                    controller_data['USB Version'] = 'USB 3.2'
                    port_counts['USB 3.2'] += 1
                elif 'usb 3.1' in desc or 'usb3.1' in desc:
                    controller_data['USB Version'] = 'USB 3.1'
                    port_counts['USB 3.1'] += 1
                elif 'usb 3.0' in desc or 'usb3.0' in desc or 'usb 3' in desc or 'xhci' in desc:
                    controller_data['USB Version'] = 'USB 3.0'
                    port_counts['USB 3.0'] += 1
                elif 'usb 2.0' in desc or 'usb2.0' in desc or 'ehci' in desc:
                    controller_data['USB Version'] = 'USB 2.0'
                    port_counts['USB 2.0'] += 1
                elif 'usb-c' in desc or 'usb type-c' in desc or 'type-c' in desc:
                    controller_data['USB Version'] = 'USB-C'
                    port_counts['USB-C'] += 1
                else:
                    controller_data['USB Version'] = 'Unknown'
                    port_counts['Unknown'] += 1
                
                ports.append(controller_data)
        except:
            pass
        
        # Get USB hubs for more detailed port count
        try:
            for hub in c.Win32_USBHub():
                hub_desc = hub.Description.lower() if hub.Description else ""
                if 'usb 3' in hub_desc or 'usb3' in hub_desc:
                    port_counts['USB 3.0'] += 1
                elif 'usb 2' in hub_desc or 'usb2' in hub_desc:
                    port_counts['USB 2.0'] += 1
        except:
            pass
        
        # Calculate totals
        total_ports = sum(port_counts.values())
        
        usb_info['Total USB Controllers'] = len(ports)
        usb_info['Port Counts'] = {k: v for k, v in port_counts.items() if v > 0}
        usb_info['Total Estimated Ports'] = total_ports
        
        if ports:
            usb_info['Controllers'] = ports
        
        return usb_info
    except Exception as e:
        return {'Error': f"Could not get USB ports info: {str(e)}"}

def get_audio_devices():
    """Get audio input/output devices (microphones, headsets, speakers)"""
    try:
        c = wmi.WMI()
        audio_devices = []
        
        # Get sound devices
        try:
            for sound in c.Win32_SoundDevice():
                audio_devices.append({
                    'Name': sound.Name or "Unknown",
                    'Manufacturer': sound.Manufacturer or "Unknown",
                    'Status': sound.Status or "Unknown",
                    'Type': 'Sound Device'
                })
        except:
            pass
        
        # Get audio endpoints (more detailed)
        try:
            # Get audio devices from PnP entities
            for device in c.Win32_PnPEntity():
                desc = device.Description.lower() if device.Description else ""
                name = device.Name.lower() if device.Name else ""
                
                # Check if it's an audio device
                if any(keyword in desc or keyword in name for keyword in 
                      ['audio', 'sound', 'microphone', 'mic', 'headset', 'headphone', 
                       'speaker', 'headphones', 'headset', 'sound card', 'audio device']):
                    device_info = {
                        'Name': device.Description or device.Name or "Unknown",
                        'Manufacturer': device.Manufacturer or "Unknown",
                        'Status': device.Status or "Unknown",
                    }
                    
                    # Determine device type
                    if 'microphone' in desc or 'mic' in desc:
                        device_info['Type'] = 'Microphone'
                    elif 'headset' in desc or 'headphone' in desc:
                        device_info['Type'] = 'Headset/Headphones'
                    elif 'speaker' in desc:
                        device_info['Type'] = 'Speaker'
                    elif 'sound card' in desc or 'audio controller' in desc:
                        device_info['Type'] = 'Sound Card'
                    else:
                        device_info['Type'] = 'Audio Device'
                    
                    # Avoid duplicates
                    if not any(d.get('Name') == device_info['Name'] for d in audio_devices):
                        audio_devices.append(device_info)
        except:
            pass
        
        return audio_devices if audio_devices else [{'Info': 'No audio devices detected'}]
    except Exception as e:
        return [{'Error': f"Could not get audio devices: {str(e)}"}]

def get_monitor_info():
    """Get monitor/display information"""
    try:
        c = wmi.WMI()
        monitors = []
        seen_monitors = set()
        
        # Get monitor information from Win32_DesktopMonitor
        try:
            for monitor in c.Win32_DesktopMonitor():
                monitor_name = monitor.Name or "Unknown"
                if monitor_name not in seen_monitors:
                    seen_monitors.add(monitor_name)
                    monitor_data = {
                        'Name': monitor_name,
                    }
                    if monitor.ScreenHeight:
                        monitor_data['Screen Height'] = f"{monitor.ScreenHeight} px"
                    if monitor.ScreenWidth:
                        monitor_data['Screen Width'] = f"{monitor.ScreenWidth} px"
                    if monitor.Status:
                        monitor_data['Status'] = monitor.Status
                    if monitor.PNPDeviceID:
                        monitor_data['PNP Device ID'] = monitor.PNPDeviceID
                    monitors.append(monitor_data)
        except:
            pass
        
        # Get detailed display configuration from Win32_DisplayConfiguration
        try:
            display_configs = []
            for display in c.Win32_DisplayConfiguration():
                config_data = {}
                if display.DeviceName:
                    config_data['Device Name'] = display.DeviceName
                if display.PelsWidth and display.PelsHeight:
                    config_data['Resolution'] = f"{display.PelsWidth}x{display.PelsHeight}"
                if display.BitsPerPel:
                    config_data['Color Depth'] = f"{display.BitsPerPel} bits"
                if display.DisplayFrequency:
                    config_data['Refresh Rate'] = f"{display.DisplayFrequency} Hz"
                if display.LogPixels:
                    config_data['DPI'] = display.LogPixels
                if config_data:
                    display_configs.append(config_data)
            
            # Merge monitor info with display configs
            if monitors and display_configs:
                for i, monitor in enumerate(monitors):
                    if i < len(display_configs):
                        monitor.update(display_configs[i])
        except:
            pass
        
        # Get additional info from GPU video controllers (resolution, refresh rate)
        try:
            gpu_configs = []
            for gpu in c.Win32_VideoController():
                if gpu.CurrentHorizontalResolution and gpu.CurrentVerticalResolution:
                    gpu_data = {
                        'Resolution': f"{gpu.CurrentHorizontalResolution}x{gpu.CurrentVerticalResolution}",
                    }
                    if gpu.CurrentRefreshRate:
                        gpu_data['Refresh Rate'] = f"{gpu.CurrentRefreshRate} Hz"
                    if gpu.CurrentNumberOfColors:
                        gpu_data['Color Depth'] = f"{gpu.CurrentNumberOfColors:,} colors"
                    if gpu.VideoModeDescription:
                        gpu_data['Video Mode'] = gpu.VideoModeDescription
                    gpu_configs.append(gpu_data)
            
            # Merge GPU configs with monitors
            if monitors and gpu_configs:
                for i, monitor in enumerate(monitors):
                    if i < len(gpu_configs):
                        # Only add if not already present
                        for key, value in gpu_configs[i].items():
                            if key not in monitor:
                                monitor[key] = value
        except:
            pass
        
        # If no monitors found via WMI, try getting from GPU info only
        if not monitors:
            try:
                for gpu in c.Win32_VideoController():
                    if gpu.CurrentHorizontalResolution and gpu.CurrentVerticalResolution:
                        monitor_data = {
                            'Name': gpu.Name or "Display",
                            'Resolution': f"{gpu.CurrentHorizontalResolution}x{gpu.CurrentVerticalResolution}",
                        }
                        if gpu.CurrentRefreshRate:
                            monitor_data['Refresh Rate'] = f"{gpu.CurrentRefreshRate} Hz"
                        if gpu.CurrentNumberOfColors:
                            monitor_data['Color Depth'] = f"{gpu.CurrentNumberOfColors:,} colors"
                        monitors.append(monitor_data)
                        break  # Just get one if no monitors detected
            except:
                pass
        
        return monitors if monitors else [{'Info': 'No monitor information detected'}]
    except Exception as e:
        return [{'Error': f"Could not get monitor info: {str(e)}"}]

def get_os_info():
    """Get operating system information"""
    try:
        return {
            'OS': platform.system(),
            'OS Version': platform.version(),
            'OS Release': platform.release(),
            'OS Architecture': platform.machine(),
            'Computer Name': platform.node(),
        }
    except Exception as e:
        return {'Error': f"Could not get OS info: {str(e)}"}

def format_specs():
    """Collect and format all system specifications"""
    specs_text = "=" * 60 + "\n"
    specs_text += "SYSTEM SPECIFICATIONS\n"
    specs_text += "=" * 60 + "\n\n"
    
    # OS Information
    specs_text += "OPERATING SYSTEM\n"
    specs_text += "-" * 60 + "\n"
    os_info = get_os_info()
    for key, value in os_info.items():
        specs_text += f"{key}: {value}\n"
    specs_text += "\n"
    
    # Motherboard Information
    specs_text += "MOTHERBOARD\n"
    specs_text += "-" * 60 + "\n"
    mb_info = get_motherboard_info()
    for key, value in mb_info.items():
        specs_text += f"{key}: {value}\n"
    specs_text += "\n"
    
    # CPU Information
    specs_text += "PROCESSOR (CPU)\n"
    specs_text += "-" * 60 + "\n"
    cpu_info = get_cpu_info()
    for key, value in cpu_info.items():
        if key == 'RAM Modules':
            continue
        specs_text += f"{key}: {value}\n"
    specs_text += "\n"
    
    # RAM Information
    specs_text += "MEMORY (RAM)\n"
    specs_text += "-" * 60 + "\n"
    ram_info = get_ram_info()
    for key, value in ram_info.items():
        if key == 'RAM Modules':
            specs_text += f"\nRAM Modules:\n"
            for i, module in enumerate(value, 1):
                specs_text += f"  Module {i}:\n"
                for mod_key, mod_value in module.items():
                    specs_text += f"    {mod_key}: {mod_value}\n"
        else:
            specs_text += f"{key}: {value}\n"
    specs_text += "\n"
    
    # GPU Information
    specs_text += "GRAPHICS (GPU)\n"
    specs_text += "-" * 60 + "\n"
    gpus = get_gpu_info()
    for i, gpu in enumerate(gpus, 1):
        specs_text += f"GPU {i}:\n"
        for key, value in gpu.items():
            specs_text += f"  {key}: {value}\n"
        specs_text += "\n"
    
    # Storage Information
    specs_text += "STORAGE\n"
    specs_text += "-" * 60 + "\n"
    storage = get_storage_info()
    for i, drive in enumerate(storage, 1):
        specs_text += f"Drive {i}:\n"
        for key, value in drive.items():
            specs_text += f"  {key}: {value}\n"
        specs_text += "\n"
    
    # Power Supply Information
    specs_text += "POWER SUPPLY (PSU)\n"
    specs_text += "-" * 60 + "\n"
    psu_info = get_psu_info()
    for key, value in psu_info.items():
        specs_text += f"{key}: {value}\n"
    specs_text += "\n"
    
    # Cooler Information
    specs_text += "COOLING SYSTEM\n"
    specs_text += "-" * 60 + "\n"
    cooler_info = get_cooler_info()
    for key, value in cooler_info.items():
        if key == 'Fans':
            specs_text += f"\nFans:\n"
            for i, fan in enumerate(value, 1):
                specs_text += f"  Fan {i}:\n"
                for fan_key, fan_value in fan.items():
                    specs_text += f"    {fan_key}: {fan_value}\n"
        elif key == 'Temperature Probes':
            specs_text += f"\nTemperature Probes:\n"
            for i, probe in enumerate(value, 1):
                specs_text += f"  Probe {i}:\n"
                for probe_key, probe_value in probe.items():
                    specs_text += f"    {probe_key}: {probe_value}\n"
        else:
            specs_text += f"{key}: {value}\n"
    specs_text += "\n"
    
    # # PCIe Slots Information
    # specs_text += "PCIe SLOTS\n"
    # specs_text += "-" * 60 + "\n"
    # pcie_info = get_pcie_slots_info()
    # for key, value in pcie_info.items():
    #     if key == 'Slot Details':
    #         specs_text += f"\nSlot Details:\n"
    #         for i, slot in enumerate(value, 1):
    #             specs_text += f"  Slot {i}:\n"
    #             for slot_key, slot_value in slot.items():
    #                 specs_text += f"    {slot_key}: {slot_value}\n"
    #     else:
    #         specs_text += f"{key}: {value}\n"
    # specs_text += "\n"
    
    # # USB Ports Information
    # specs_text += "USB PORTS\n"
    # specs_text += "-" * 60 + "\n"
    # usb_info = get_usb_ports_info()
    # for key, value in usb_info.items():
    #     if key == 'Port Counts':
    #         specs_text += f"Port Types:\n"
    #         for port_type, count in value.items():
    #             specs_text += f"  {port_type}: {count}\n"
    #     elif key == 'Controllers':
    #         specs_text += f"\nUSB Controllers:\n"
    #         for i, controller in enumerate(value, 1):
    #             specs_text += f"  Controller {i}:\n"
    #             for ctrl_key, ctrl_value in controller.items():
    #                 specs_text += f"    {ctrl_key}: {ctrl_value}\n"
    #     else:
    #         specs_text += f"{key}: {value}\n"
    # specs_text += "\n"
    
    # # Monitor Information
    # specs_text += "MONITORS/DISPLAYS\n"
    # specs_text += "-" * 60 + "\n"
    # monitors = get_monitor_info()
    # for i, monitor in enumerate(monitors, 1):
    #     specs_text += f"Monitor {i}:\n"
    #     for key, value in monitor.items():
    #         specs_text += f"  {key}: {value}\n"
    #     specs_text += "\n"
    
    # # Audio Devices (Mic, Headset, etc.)
    # specs_text += "AUDIO DEVICES\n"
    # specs_text += "-" * 60 + "\n"
    # audio_devices = get_audio_devices()
    # for i, device in enumerate(audio_devices, 1):
    #     specs_text += f"Device {i}:\n"
    #     for key, value in device.items():
    #         specs_text += f"  {key}: {value}\n"
    #     specs_text += "\n"
    
    # # Connected Devices (other peripherals)
    # specs_text += "CONNECTED DEVICES\n"
    # specs_text += "-" * 60 + "\n"
    # devices = get_connected_devices()
    # # Limit to first 20 devices to avoid clutter
    # for i, device in enumerate(devices[:20], 1):
    #     specs_text += f"Device {i}:\n"
    #     for key, value in device.items():
    #         specs_text += f"  {key}: {value}\n"
    #     specs_text += "\n"
    
    # if len(devices) > 20:
    #     specs_text += f"... and {len(devices) - 20} more devices\n\n"
    
    specs_text += "=" * 60 + "\n"
    specs_text += f"Generated on: {platform.node()}\n"
    specs_text += "=" * 60
    
    return specs_text

def display_specs():
    """Display specs in a textbox window and copy to clipboard"""
    specs_text = format_specs()
    
    # Create GUI window
    root = tk.Tk()
    root.title("System Specifications")
    root.geometry("800x700")
    
    # Create scrolled text widget
    text_widget = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=80, height=40, font=("Consolas", 10))
    text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    # Insert specs text
    text_widget.insert(tk.END, specs_text)
    text_widget.config(state=tk.DISABLED)  # Make read-only
    
    # Copy to clipboard
    root.clipboard_clear()
    root.clipboard_append(specs_text)
    root.update()  # Required for clipboard to work
    
    # Status label
    status_label = tk.Label(root, text="✓ Specifications copied to clipboard!", 
                           fg="green", font=("Arial", 10, "bold"))
    status_label.pack(pady=5)
    
    # Close button
    close_button = tk.Button(root, text="Close", command=root.quit, width=20)
    close_button.pack(pady=5)
    
    # Run GUI
    root.mainloop()

if __name__ == "__main__":
    try:
        display_specs()
    except Exception as e:
        print(f"Error: {str(e)}")
        print("\nPlease make sure you have installed the required packages:")
        print("pip install psutil wmi")
        input("Press Enter to exit...")

