import adsk.core
import adsk.fusion
import traceback
import os

# Global list to keep handlers alive
handlers = []

CMD_ID = 'FusionSmartExporter'
CMD_NAME = 'Smart Export'
CMD_DESC = 'Export selected components with selected format'
WORKSPACE_ID = 'FusionSolidEnvironment' # Design Workspace
PANEL_ID = 'HarshithCustomPanel_v3' 
PANEL_NAME = 'CUSTOMISED BY HARSHITH'

def get_app_objects():
    app = adsk.core.Application.get()
    ui = app.userInterface
    design = adsk.fusion.Design.cast(app.activeProduct)
    return app, ui, design

# ------------------------------
# Execute Handler
# ------------------------------
class ExportExecuteHandler(adsk.core.CommandEventHandler):
    def __init__(self):
        super().__init__()

    def notify(self, args):
        app, ui, design = get_app_objects()
        if not design:
            ui.messageBox('No active design found.')
            return

        try:
            exportMgr = design.exportManager
            inputs = args.command.commandInputs
            
            # Get selection from the dialog input
            selectionInput = inputs.itemById('selectionInput')
            formatInput = inputs.itemById('formatSelect')
            
            if selectionInput.selectionCount == 0:
                ui.messageBox('Please select at least one body or component.')
                return

            # Find valid components/bodies to export
            entities_to_export = []
            for i in range(selectionInput.selectionCount):
                sel = selectionInput.selection(i)
                entity = sel.entity
                entities_to_export.append(entity)

            exportFormat = formatInput.selectedItem.name

            # Ask for folder
            dlg = ui.createFolderDialog()
            dlg.title = 'Select Export Folder'
            if dlg.showDialog() != adsk.core.DialogResults.DialogOK:
                return
            folder = dlg.folder

            # Progress Dialog
            progress = ui.createProgressDialog()
            progress.isCancelButtonShown = True
            progress.show('Exporter', 'Preparing export...', 0, len(entities_to_export))
            
            error_count = 0
            success_count = 0
            
            for i, entity in enumerate(entities_to_export):
                if progress.wasCancelled:
                    break
                    
                name = entity.name if hasattr(entity, 'name') else f'Entity_{i}'
                progress.message = f'Exporting {name} ({i+1}/{len(entities_to_export)})'
                progress.progressValue = i
                adsk.doEvents()

                # Sanitize filename
                safe_name = "".join([c if c.isalnum() or c in (' ', '_', '-') else '_' for c in name]).strip().replace(' ', '_')
                
                # Prepare Export Options
                opts = None
                try:
                    # Determine component if needed
                    comp = None
                    if isinstance(entity, adsk.fusion.Component):
                        comp = entity
                    elif isinstance(entity, adsk.fusion.Occurrence):
                        comp = entity.component
                    elif hasattr(entity, 'parentComponent'):
                        comp = entity.parentComponent

                    if exportFormat == 'STEP':
                        path = os.path.join(folder, f'{safe_name}.step')
                        opts = exportMgr.createSTEPExportOptions(path, comp if comp else entity)
                    elif exportFormat == 'IGES':
                        path = os.path.join(folder, f'{safe_name}.igs')
                        opts = exportMgr.createIGESExportOptions(path, comp if comp else entity)
                    elif exportFormat == 'SAT':
                        path = os.path.join(folder, f'{safe_name}.sat')
                        opts = exportMgr.createSATExportOptions(path, comp if comp else entity)
                    elif exportFormat in ['STL', 'DMT']:
                        # .dmt is exported as an optimized binary mesh
                        ext = '.stl' if exportFormat == 'STL' else '.dmt'
                        path = os.path.join(folder, f'{safe_name}{ext}')
                        opts = exportMgr.createSTLExportOptions(entity, path)
                        
                        # Optimized settings for balancing size and 0.01mm accuracy:
                        opts.isBinaryFormat = True 
                        opts.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementMedium
                        
                        # Apply the specific tolerance requested by user (0.01mm = 0.001cm)
                        # By using 'Medium' first, we get Autodesk's default optimized angles.
                        opts.surfaceDeviationDistance = 0.001 
                    elif exportFormat == 'F3D':
                        path = os.path.join(folder, f'{safe_name}.f3d')
                        opts = exportMgr.createFusionArchiveExportOptions(path)

                    if opts:
                        exportMgr.execute(opts)
                        
                        # Fix for Fusion 360 automatically appending .stl to DMT files
                        if exportFormat == 'DMT':
                            # If Fusion created 'name.dmt.stl', rename it to 'name.dmt'
                            expected_path = os.path.join(folder, f'{safe_name}.dmt')
                            auto_appended_path = expected_path + '.stl'
                            
                            if os.path.exists(auto_appended_path):
                                # Remove existing .dmt if it exists before renaming
                                if os.path.exists(expected_path):
                                    os.remove(expected_path)
                                os.rename(auto_appended_path, expected_path)

                        success_count += 1
                    else:
                        error_count += 1
                except:
                    error_count += 1
                
                adsk.doEvents()

            progress.hide()
            
            if progress.wasCancelled:
                ui.messageBox('Export cancelled.')
            elif error_count > 0:
                ui.messageBox(f'Export completed: {success_count} success, {error_count} failed.')
            else:
                if exportFormat == 'DMT':
                    ui.messageBox(f'Successfully exported {success_count} DMT files.')
                else:
                    ui.messageBox(f'Successfully exported {success_count} files.')

        except:
            ui.messageBox('Export failed:\n{}'.format(traceback.format_exc()))

# ------------------------------
# Command Created Handler
# ------------------------------
class ExportCommandCreatedHandler(adsk.core.CommandCreatedEventHandler):
    def __init__(self):
        super().__init__()

    def notify(self, args):
        try:
            cmd = args.command
            inputs = cmd.commandInputs

            # Selection input for Bodies or Components
            selInput = inputs.addSelectionInput('selectionInput', 'Select Bodies/Components', 'Select bodies or components')
            selInput.addSelectionFilter('Bodies')
            selInput.addSelectionFilter('Occurrences')
            selInput.setSelectionLimits(1, 0) # Minimum 1, no maximum

            # Format selection
            dropdown = inputs.addDropDownCommandInput(
                'formatSelect', 
                'Export Format', 
                adsk.core.DropDownStyles.TextListDropDownStyle
            )
            dropdown.listItems.add('DMT', True) # Default to DMT
            dropdown.listItems.add('STEP', False)
            dropdown.listItems.add('IGES', False)
            dropdown.listItems.add('STL', False)
            dropdown.listItems.add('F3D', False)

            # Connect execute
            onExecute = ExportExecuteHandler()
            cmd.execute.add(onExecute)
            handlers.append(onExecute)
            
        except:
            app, ui, design = get_app_objects()
            ui.messageBox('Failed to create command:\n{}'.format(traceback.format_exc()))

# ------------------------------
# Add-in Start/Stop
# ------------------------------
def run(context):
    try:
        app, ui, design = get_app_objects()
        
        # Clean up existing command definition
        cmdDef = ui.commandDefinitions.itemById(CMD_ID)
        if cmdDef:
            cmdDef.deleteMe()
            
        # Create command definition
        # Icons are located in ./resources/SmartExport/
        iconPath = os.path.join(os.path.dirname(__file__), 'resources', 'SmartExport')
        cmdDef = ui.commandDefinitions.addButtonDefinition(
            CMD_ID, 
            CMD_NAME, 
            CMD_DESC, 
            iconPath
        )

        onCreated = ExportCommandCreatedHandler()
        cmdDef.commandCreated.add(onCreated)
        handlers.append(onCreated)

        # UI Placement: Design Workspace -> Custom Panel
        workspace = ui.workspaces.itemById(WORKSPACE_ID)
        
        # Search for existing panel by name first (important for shared panels)
        panel = None
        for p in workspace.toolbarPanels:
            if p.name.upper() == PANEL_NAME.upper():
                panel = p
                break
        
        # If not found by name, try find by ID or create it
        if not panel:
            panel = workspace.toolbarPanels.itemById(PANEL_ID)
                
        if not panel:
            panel = workspace.toolbarPanels.add(PANEL_ID, PANEL_NAME)

        if panel:
            control = panel.controls.itemById(CMD_ID)
            if not control:
                control = panel.controls.addCommand(cmdDef)
                control.isPromoted = True
                control.isPromotedByDefault = True

    except:
        app, ui, design = get_app_objects()
        ui.messageBox('Add-in start failed:\n{}'.format(traceback.format_exc()))

def stop(context):
    try:
        app, ui, design = get_app_objects()
        
        workspace = ui.workspaces.itemById(WORKSPACE_ID)
        
        # Find panel by Name first
        panel = None
        for p in workspace.toolbarPanels:
            if p.name.upper() == PANEL_NAME.upper():
                panel = p
                break
        
        if not panel:
            panel = workspace.toolbarPanels.itemById(PANEL_ID)

        if panel:
            ctrl = panel.controls.itemById(CMD_ID)
            if ctrl:
                ctrl.deleteMe()
            
            # Optional: Delete panel if it was created by us and is now empty
            # But typically if it's a shared panel, we leave it alone.
            if panel.id == PANEL_ID and panel.controls.count == 0:
                panel.deleteMe()

        cmdDef = ui.commandDefinitions.itemById(CMD_ID)
        if cmdDef:
            cmdDef.deleteMe()

    except:
        pass
