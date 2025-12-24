# Fusion Exporter Add-in

A professional utility for Autodesk Fusion 360 designed to streamline the export of manufacturing-ready data. This add-in provides a high-performance, lag-free experience for exporting bodies and components into various formats, specifically optimized for PowerMill and other manufacturing software.

## Features

- **Format Support**: Export to DMT (Delcam Machining Triangles), STEP, IGES, STL, and F3D.
- **DMT Optimization**: Uses high-precision (0.01mm) binary mesh export for the smallest possible file sizes without losing detail.
- **Custom UI**: Integrates seamlessly into the Fusion 360 Design workspace under a custom "CUSTOMISED BY HARSHITH" panel.
- **Lag-Free Experience**: Built-in progress dialog and event handling prevent Fusion 360 from showing "Not Responding" during large exports.
- **Smart Selection**: Direct in-command selection for bodies, components, and assemblies.
- **Sanitized Naming**: Automatically cleans file names to be compatible with all operating systems.

## Installation

1. Copy the `Exporter` folder to your Fusion 360 Add-ins directory.
   - **Windows**: `%AppData%\Roaming\Autodesk\Autodesk Fusion 360\API\AddIns`
   - **macOS**: `~/Library/Application Support/Autodesk/Autodesk Fusion 360/API/AddIns`
2. Open Fusion 360.
3. Go to `Utilities` > `Add-ins` > `Add-ins` tab.
4. Select `Exporter` and click `Run`.

## How to Use

1. Navigate to the **Solid** tab in the **Design** workspace.
2. Find the **Smart Export** button in the **CUSTOMISED BY HARSHITH** panel.
3. Select the bodies or components you wish to export in the selection box.
4. Choose your desired format (DMT is the default optimized choice).
5. Click **OK** and select the destination folder on your computer.

## Author

Developed by HARSHITH S
