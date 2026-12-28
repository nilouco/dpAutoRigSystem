from functools import partial

from maya import cmds


class MainUI:
    def __init__(self, ar):
        self.ar = ar
    
    
    def create_ui(self):
        """ Start the main UI, menus and layouts for dpAutoRigSystem through workspaceControl.
        """
        if cmds.workspaceControl(self.ar.data.workspace_control_name, query=True, exists=True):
            cmds.workspaceControl(self.ar.data.workspace_control_name, edit=True, close=True)
        ui_call_script = f"import dpAutoRigSystem; from dpAutoRigSystem.core import main; ar = main.Start({self.ar.dev}, intro=False); ar.auto_rig_ui.show_ui();"
        cmds.workspaceControl(
                                self.ar.data.workspace_control_name, 
                                retain=False,
                                floating=False,
                                minimumWidth=400,
                                initialWidth=400,
                                minimumHeight=515,
                                initialHeight=715,
                                widthProperty='preferred',
                                visible=True,
                                loadImmediately=True,
                                label='dpAutoRigSystem',
                                uiScript=ui_call_script
                                )
    
    
    def show_ui(self):
        """ Call mainUI method and the following instructions to check optionVars, refresh UI elements, start the scriptJobs and close loading window.
        """
        start_selections = cmds.ls(selection=True)
        self.create_main_ui()
        self.ar.ui_manager.delete_exist_window(True)
        self.ar.ui_manager.set_ui_state(True)
        self.ar.filler.fill_libraries()
        self.ar.ui_manager.refresh_ui()
        self.ar.agree.load_terms_cond()
        self.ar.updater.load_update()
        self.ar.job.garbage_collector()
        self.ar.job.start_jobs()
        self.ar.opening.close_opening_ui()
        cmds.select(start_selections)
        print(f"dpAutoRigSystem {self.ar.data.lang['i346_loadedSuccess']}")


    def create_main_ui(self):
        """ Create the layouts inside of the mainLayout. Here will be the entire User Interface.
        """
        self.create_menu()
        self.create_layout()
        cmds.tabLayout('main_tab', edit=True, tabLabel=(
                                                        ('rigging_tab', 'Rigging'),
                                                        ('skinning_tab', 'Skinning'),
                                                        ('controllers_tab', self.ar.data.lang['i342_controllers']),
                                                        ('tools_tab', self.ar.data.lang['i343_tools']),
                                                        ('validator_tab', self.ar.data.lang['v000_validator']),
                                                        ('rebuilder_tab', self.ar.data.lang['r000_rebuilder']))
                                                        )


    def create_menu(self):
        cmds.menuBarLayout('main_menu_bar', parent=self.ar.data.workspace_control_name)
        self.create_settings_menu()
        self.create_the_create_menu()
        self.create_window_menu()
        self.create_help_menu()
        self.create_dev_menu()
        cmds.menu('main_version_menu_txt', label=self.ar.data.version, helpMenu=True, parent='main_menu_bar')


    def create_settings_menu(self):
        cmds.menu('settings_menu', label=self.ar.data.lang['i369_settings'], parent='main_menu_bar')
        self.create_radio_menu(self.ar.data.lang['i151_language'], 'settings_menu', self.ar.data.lang['_preset'].lower(), self.ar.data.lang_preset_data, self.ar.data.language_option_var)
        self.create_radio_menu(f"{self.ar.data.lang['v000_validator']}_{self.ar.data.lang['c051_preset']}", 'settings_menu', self.ar.data.validator_preset['_preset'].lower(), self.ar.data.validator_preset_data, self.ar.data.validator_option_var)
        self.create_radio_menu(f"{self.ar.data.lang['i189_curve']}_{self.ar.data.lang['c051_preset']}", 'settings_menu', self.ar.data.curve_preset['_preset'].lower(), self.ar.data.curve_preset_data, self.ar.data.curve_option_var)
        self.create_radio_menu(f"{self.ar.data.lang['i189_curve']}_{self.ar.data.lang['i103_degree']}", 'settings_menu', self.ar.data.degree, {degree:n for n, degree in enumerate(self.ar.data.degrees)}, self.ar.data.degree_option_var)
        # options
        cmds.menuItem('options_mi', label=self.ar.data.lang['i002_options'], subMenu=True, parent='settings_menu')
        cmds.menuItem('opt_colorize_curve_mi', label=self.ar.data.lang['i065_colorizeCtrl'], checkBox=self.ar.data.colorize_curve, command=self.ar.opt.set_colorize_curve, parent='options_mi')
        cmds.menuItem('opt_supplementary_attr_mi', label=self.ar.data.lang['i066_addAttr'], checkBox=self.ar.data.supplementary_attr, command=self.ar.opt.set_supplementary_attr, parent='options_mi')
        cmds.menuItem('opt_display_joint_mi', label=self.ar.data.lang['i009_displayJointsCB'], checkBox=self.ar.data.display_joint, command=self.ar.opt.set_display_joint, parent='options_mi')
        cmds.menuItem('opt_display_sub_shape_mi', label=self.ar.data.lang['i031_displaySubShapeCB'], checkBox=self.ar.data.display_sub_shape, command=self.ar.opt.set_display_sub_shape, parent='options_mi')
        cmds.menuItem('opt_display_temp_grp_mi', label=self.ar.data.lang['i183_hideGuideGrp'], checkBox=self.ar.data.display_temp_grp, command=self.ar.opt.set_display_temp_grp, parent='options_mi')
        cmds.menuItem('opt_integrate_module_mi', label=self.ar.data.lang['i010_composeCB'], checkBox=self.ar.data.compose_all, command=self.ar.opt.set_compose_all, parent='options_mi')
        cmds.menuItem('opt_default_render_layer_mi', label=self.ar.data.lang['i004_defaultRL'], checkBox=self.ar.data.default_render_layer, command=self.ar.opt.set_default_render_layer, parent='options_mi')
        cmds.menuItem('opt_prefix_mi', label=f"{self.ar.data.lang['i272_set']} {self.ar.data.lang['i144_prefix']}", command=self.ar.opt.set_prefix, parent='settings_menu')
        cmds.menuItem('opt_reset_options_mi', label=self.ar.data.lang['i271_reset'], command=self.ar.opt.reset_options_to_default, parent='settings_menu')


    def create_the_create_menu(self):
        cmds.menu('create_menu', label=self.ar.data.lang['i158_create'], parent='main_menu_bar')
        cmds.menuItem('template_mi', label='Template', command=self.ar.maker.create_template, parent='create_menu')
        cmds.menuItem('translator_mi', label='Translator', command=self.ar.translator.translator_ui, parent='create_menu')
        cmds.menuItem('pipeliner_mi', label='Pipeliner', command=self.ar.pipeline_ui.create_ui, parent='create_menu')
        cmds.menuItem('create_curve_preset_mi', label='Curve Preset', command=partial(self.ar.config.create_preset, 'curve', self.ar.data.curve_preset_folder, True), parent='create_menu')
        cmds.menuItem('create_validator_preset_mi', label='Validator Preset', command=partial(self.ar.config.create_preset, 'validator', self.ar.data.validate_preset_folder, False), parent='create_menu')


    def create_window_menu(self):
        cmds.menu('window_menu', label=self.ar.data.lang['c079_window'], parent='main_menu_bar')
        cmds.menuItem('dev_mode_mi', label='Dev mode', checkBox=self.ar.dev, command=self.ar.ui_manager.reload_dev_mode_ui, parent='window_menu')
        cmds.menuItem('reload_ui_mi', label=f"{self.ar.data.lang['i370_reload']} UI", command=self.ar.ui_manager.reload_ui, parent='window_menu')
        cmds.menuItem('quit_mi', label=self.ar.data.lang['i371_quit'], command=self.ar.ui_manager.delete_exist_window, parent='window_menu')


    def create_help_menu(self):
        cmds.menu('help_menu', label=self.ar.data.lang['i372_help'], parent='main_menu_bar')
        cmds.menuItem('about_mi', label=self.ar.data.lang['m015_about'], command=partial(self.ar.logger.infoWin, 'm015_about', 'i006_aboutDesc', self.ar.data.version, 'center', 305, 250), parent='help_menu')
        cmds.menuItem('author_mi', label=self.ar.data.lang['m016_author'], command=partial(self.ar.logger.infoWin, 'm016_author', 'i007_authorDesc', None, 'center', 305, 250), parent='help_menu')
        cmds.menuItem('collaborators_mi', label=self.ar.data.lang['i165_collaborators'], command=partial(self.ar.logger.infoWin, 'i165_collaborators', 'i166_collabDesc', f"\n\n{self.ar.data.lang['_collaborators']}", 'center', 305, 250), parent='help_menu')
        cmds.menuItem('donate_mi', label=self.ar.data.lang['i167_donate'], command=partial(self.ar.donate_ui.create_ui), parent='help_menu')
        cmds.menuItem('idiom_mi', label=self.ar.data.lang['m009_idioms'], command=partial(self.ar.logger.infoWin, 'm009_idioms', 'i012_idiomsDesc', None, 'center', 305, 250), parent='help_menu')
        cmds.menuItem('terms_mi', label=self.ar.data.lang['i373_termsConditions'], command=self.ar.agree.ask_terms_cond, parent='help_menu')
        cmds.menuItem('update_mi', label=self.ar.data.lang['i089_update'], command=partial(self.ar.updater.check_for_update, True), parent='help_menu')
        cmds.menuItem('help_mi', label='Wiki...', command=partial(self.ar.web.visit_website, self.ar.data.wiki_url), parent='help_menu')


    def create_dev_menu(self):
        cmds.menu('dev_menu', label='Dev', visible=self.ar.dev, parent='main_menu_bar')
        cmds.menuItem('verbose_mi', label='Verbose - TO DO', checkBox=self.ar.data.verbose, command=self.ar.opt.set_verbose, parent='dev_menu')
        cmds.menuItem('check_guides_mi', label='Check guides', subMenu=True, parent='dev_menu')
        cmds.menuItem('check_imported_guides_mi', label='Imported guides', command=partial(self.ar.filler.check_imported_guides, True), parent='check_guides_mi')
        cmds.menuItem('check_guide_nets_mi', label='Guide networks', command=self.ar.filler.check_guide_nets, parent='check_guides_mi')
        cmds.menuItem('check_guide_versions_mi', label='Guide versions', command=self.ar.filler.check_guide_versions, parent='check_guides_mi')
        cmds.menuItem('end_progress_window_mi', label='End progress window', command=partial(self.ar.ui_manager.set_progress, end_it=True), parent='dev_menu')


    def create_radio_menu(self, name, parent_menu, current, data, option_var=None):
        menu_name = f"{name}_menu"
        collection_name = f"{name}_rbc"
        cmds.menuItem(menu_name, label=name.capitalize().replace('_', ' '), parent=parent_menu, subMenu=True)
        cmds.radioMenuItemCollection(collection_name)
        for item in data:
            if name == 'curve_degree':
                cmds.menuItem(f"{item}_mi", label=item.capitalize().replace('_', ' '), radioButton=False, collection=collection_name, command=partial(self.ar.opt.change_degree, item), parent=menu_name)
            elif name == 'validator_preset':
                cmds.menuItem(f"{item}_mi", label=item.capitalize().replace('_', ' '), radioButton=False, collection=collection_name, command=partial(self.ar.opt.change_validator_preset, item), parent=menu_name)
            elif name == 'curve_preset':
                cmds.menuItem(f"{item}_mi", label=item.capitalize().replace('_', ' '), radioButton=False, collection=collection_name, command=partial(self.ar.opt.set_curve_preset, item), parent=menu_name)
            else: #language
                cmds.menuItem(f"{item}_mi", label=item.capitalize().replace('_', ' '), radioButton=False, collection=collection_name, command=partial(self.ar.ui_manager.reload_ui, option_var, item), parent=menu_name)
        if cmds.menuItem(f"{current}_mi", exists=True):
            cmds.menuItem(f"{current}_mi", edit=True, radioButton=True, collection=collection_name)
        else:
            raise ValueError(f"Not found {current} menu.")


    def create_layout(self):
        cmds.formLayout('main_layout')#, parent='dpAutoRigSystemWC')
        cmds.tabLayout('main_tab', innerMarginWidth=5, innerMarginHeight=5, parent='main_layout')
        cmds.formLayout('main_layout', edit=True, attachForm=(('main_tab', 'top', 0), ('main_tab', 'left', 0), ('main_tab', 'bottom', 0), ('main_tab', 'right', 0)))
        self.create_rigging_layout()
        self.create_skinning_layout()
        self.create_controllers_layout()
        self.create_tools_layout()
        self.create_validator_layout()
        self.create_rebuilder_layout()


    def create_rigging_layout(self):
        cmds.formLayout('rigging_tab', numberOfDivisions=100, parent='main_tab')
        # top left
        cmds.columnLayout('rig_header_cl', adjustableColumn=True, height=20, parent='rigging_tab')
        cmds.text('rig_guides_txt', label=self.ar.data.lang['i000_guides'], font='boldLabelFont', width=150, align='center', parent='rig_header_cl')
        # top right
        cmds.rowColumnLayout('rig_header_rcl', numberOfColumns=2, adjustableColumn=1, columnWidth=(120, 50), parent='rigging_tab')
        cmds.text('rig_modules_txt', label=self.ar.data.lang['i001_modules'], font='boldLabelFont', width=150, align='center', parent='rig_header_rcl')
        cmds.iconTextButton('rig_tri_collapse_guides_itb', image=self.ar.data.icon['tri_down'], annotation=self.ar.data.lang['i348_triangleIconAnn'], command=partial(self.ar.ui_manager.collapse_all_fl, 'rig_tri_collapse_guides_itb', 0), width=17, height=17, style='iconOnly', align='right', parent='rig_header_rcl')
        # middle left
        cmds.scrollLayout('rig_guides_start_sl', width=160, parent='rigging_tab')
        cmds.frameLayout('rig_guides_standard_fl', label=self.ar.data.lang['i030_standard'], width=140, collapsable=True, collapse=False, parent='rig_guides_start_sl')
        # -> rig_guides_standard_fl it will be populated here by guides of standard library...
        cmds.separator(style='none', height=10, width=120, parent='rig_guides_start_sl')
        cmds.frameLayout('rig_guides_template_fl', label=self.ar.data.lang['v001_template'], width=140, collapsable=True, collapse=False, parent='rig_guides_start_sl')
        # -> rig_guides_template_fl it will be populated here by guides of composed templates read from json...
        # middle right
        cmds.scrollLayout('rig_guides_inst_sl', width=120, parent='rigging_tab')
        cmds.columnLayout('rig_guides_inst_cl', adjustableColumn=True, width=120, parent='rig_guides_inst_sl')
        # -> rig_guides_inst_cl it will be populated here by created instances of modules...
        # edit selected module layout
        cmds.frameLayout('rig_edit_selected_module_fl', label=f"{self.ar.data.lang['i011_editSelected']} {self.ar.data.lang['i143_module']}", collapsable=True, collapse=self.ar.data.collapse_edit_sel_mod, parent='rigging_tab')
        cmds.columnLayout('rig_selected_module_cl', adjustableColumn=True, parent='rig_edit_selected_module_fl')
        # footer
        cmds.columnLayout('rig_footer_cl', adjustableColumn=True, parent='rigging_tab')
        cmds.text('rig_prefix_txt', label='', font='boldLabelFont', height=25, visible=False, parent='rig_footer_cl')
        cmds.button('rig_all_bt', label=self.ar.data.lang['i020_rigAll'], annotation=self.ar.data.lang['i021_rigAllDesc'], backgroundColor=(0.6, 1.0, 0.6), command=self.ar.maker.rig_all, parent='rig_footer_cl')
        cmds.separator(style='none', height=5, parent='rig_footer_cl')
        # this text will be actualized by the number of module instances created in the scene...
        cmds.text('rig_footer_txt', label=f"# {self.ar.data.lang['i005_footerRigging']}", align='center', parent='rig_footer_cl')
        # edit formLayout in order to get a good scalable window:
        cmds.formLayout('rigging_tab', edit=True,
                        attachForm=[
                                    ('rig_header_cl', 'top', 7),
                                    ('rig_header_cl', 'left', 5),
                                    ('rig_header_rcl', 'top', 5),
                                    ('rig_header_rcl', 'right', 5),
                                    ('rig_guides_start_sl', 'left', 5),
                                    ('rig_guides_inst_sl', 'right', 5),
                                    ('rig_edit_selected_module_fl', 'left', 5),
                                    ('rig_edit_selected_module_fl', 'right', 5),
                                    ('rig_footer_cl', 'left', 5),
                                    ('rig_footer_cl', 'bottom', 5),
                                    ('rig_footer_cl', 'right', 5)
                                    ],
                        attachControl=[ 
                                        ('rig_guides_start_sl', 'top', 5, 'rig_header_cl'),
                                        ('rig_header_rcl', 'left', 5, 'rig_header_cl'),
                                        ('rig_guides_start_sl', 'bottom', 5, 'rig_edit_selected_module_fl'),
                                        ('rig_guides_inst_sl', 'top', 5, 'rig_header_cl'),
                                        ('rig_guides_inst_sl', 'bottom', 5, 'rig_edit_selected_module_fl'),
                                        ('rig_guides_inst_sl', 'left', 5, 'rig_guides_start_sl'),
                                        ('rig_edit_selected_module_fl', 'bottom', 5, 'rig_footer_cl')
                                        ],
                        attachNone=[('rig_footer_cl', 'top')]
                        )


    def create_skinning_layout(self):
        cmds.formLayout('skinning_tab', numberOfDivisions=100, parent='main_tab')
        cmds.scrollLayout('skin_main_sl', parent='skinning_tab')
        cmds.columnLayout('skin_main_cl', adjustableColumn=True, rowSpacing=10, parent='skin_main_sl')
        cmds.frameLayout('skin_create_fl', label=f"{self.ar.data.lang['i158_create']} SkinCluster", collapsable=True, collapse=False, marginHeight=10, marginWidth=10, parent='skin_main_cl')
        cmds.paneLayout('skin_create_v2_pl', configuration='vertical2', separatorThickness=2.0, parent='skin_create_fl')
        # left
        cmds.columnLayout('skin_joint_cl', adjustableColumn=True, width=170, parent='skin_create_v2_pl')
        cmds.radioCollection('skin_joint_rc', parent='skin_joint_cl')
        cmds.radioButton('skin_all_joint_rb', label=self.ar.data.lang['i022_listAllJnts'], annotation='allJoints', onCommand=self.ar.filler.populate_joints, parent='skin_joint_cl') #all joints
        cmds.radioButton('skin_dpar_joint_rb', label=self.ar.data.lang['i023_listdpARJnts'], annotation='dpARJoints', onCommand=self.ar.filler.populate_joints, parent='skin_joint_cl')
        cmds.rowColumnLayout('skin_joint_display_rcl', numberOfColumns=3, columnWidth=[(1, 45), (2, 45), (3, 45)], columnAlign=[(1, 'left'), (2, 'left'), (3, 'left')], columnAttach=[(1, 'left', 10), (2, 'left', 10), (3, 'left', 10)], parent='skin_joint_cl')
        cmds.checkBox('skin_jnt_cb', label='Jnt', annotation='Skinned Joints', align='left', value=1, changeCommand=self.ar.filler.populate_joints, parent='skin_joint_display_rcl')
        cmds.checkBox('skin_jar_cb', label='Jar', annotation='Skinned Articulation Joints', align='left', value=1, changeCommand=self.ar.filler.populate_joints, parent='skin_joint_display_rcl')
        cmds.checkBox('skin_jad_cb', label='Jad', annotation='Skinned Additional Joints', align='left', value=1, changeCommand=self.ar.filler.populate_joints, parent='skin_joint_display_rcl')
        cmds.checkBox('skin_jcr_cb', label='Jcr', annotation='Skinned Corrective Joints', align='left', value=1, changeCommand=self.ar.filler.populate_joints, parent='skin_joint_display_rcl')
        cmds.checkBox('skin_jis_cb', label='Jis', annotation='Indirect Skinning Joints', align='left', value=1, changeCommand=self.ar.filler.populate_joints, parent='skin_joint_display_rcl')
        cmds.textField('skin_joint_name_tf', width=30, changeCommand=self.ar.filler.populate_joints, parent='skin_joint_cl')
        cmds.separator(style='none', height=3, parent='skin_joint_cl')
        cmds.textScrollList('skin_joint_tsl', width=30, height=500, allowMultiSelection=True, selectCommand=self.ar.ui_manager.update_skinning_footer, parent='skin_joint_cl')
        # -> skin_joint_tsl it'll be populated by joints...
        cmds.radioCollection('skin_joint_rc', edit=True, select='skin_dpar_joint_rb')
        # right
        cmds.columnLayout('skin_geo_cl', adjustableColumn=True, width=170, parent='skin_create_v2_pl')
        cmds.radioCollection('skin_geo_rc', parent='skin_geo_cl')
        cmds.radioButton('skin_all_geo_rb', label=self.ar.data.lang['i026_listAllJnts'], annotation='allGeoms', onCommand=self.ar.filler.populate_geometries, parent='skin_geo_cl') #all geometries
        cmds.radioButton('skin_selected_geo_rb', label=self.ar.data.lang['i027_listSelJnts'], annotation='selGeoms', onCommand=self.ar.filler.populate_geometries, parent='skin_geo_cl')
        cmds.checkBox('skin_geo_long_name_cb', label=self.ar.data.lang['i073_displayLongName'], align='left', value=1, changeCommand=self.ar.filler.populate_geometries, parent='skin_geo_cl')
        cmds.checkBox('skin_log_win_cb', label=self.ar.data.lang['i286_displaySkinLog'], align='left', value=1, parent='skin_geo_cl')
        cmds.separator(style='none', height=2, parent='skin_geo_cl')
        cmds.textField('skin_geo_name_tf', width=30, changeCommand=self.ar.filler.populate_geometries, parent='skin_geo_cl')
        cmds.separator(style='none', height=3, parent='skin_geo_cl')
        cmds.textScrollList('skin_geo_tcl', width=30, height=500, allowMultiSelection=True, selectCommand=self.ar.ui_manager.update_skinning_footer, parent='skin_geo_cl' )
        # -> skin_geo_tcl it'll be populated by geometries...
        cmds.radioCollection('skin_geo_rc', edit=True, select='skin_selected_geo_rb')
        # footer
        cmds.columnLayout('skin_footer_cl', adjustableColumn=True, parent='skin_create_fl')
        cmds.separator(style='none', height=3, parent='skin_footer_cl')
        cmds.button('skin_create_bt', label=self.ar.data.lang['i028_skinButton'], backgroundColor=(0.5, 0.8, 0.8), command=partial(self.skin_from_ui), parent='skin_footer_cl')
        cmds.paneLayout('skin_add_remove_v2_pl', configuration='vertical2', separatorThickness=2.0, parent='skin_footer_cl')
        cmds.button('skin_add_bt', label=self.ar.data.lang['i063_skinAddBtn'], backgroundColor=(0.7, 0.9, 0.9), command=partial(self.skin_from_ui, 'Add'), parent='skin_add_remove_v2_pl')
        cmds.button('skin_remove_bt', label=self.ar.data.lang['i064_skinRemBtn'], backgroundColor=(0.1, 0.3, 0.3), command=partial(self.skin_from_ui, 'Remove'), parent='skin_add_remove_v2_pl')
        cmds.separator(style='none', height=5, parent='skin_footer_cl')
        # this text will be actualized by the number of joints and geometries in the textScrollLists for skinning:
        cmds.text('skin_footer_txt', align='center', label=f"0 {self.ar.data.lang['i025_joints']} 0 {self.ar.data.lang['i024_geometries']}", parent='skin_footer_cl')
        # skin copy
        cmds.frameLayout('skin_copy_fl', label=f"{self.ar.data.lang['i287_copy']} Skinning", collapsable=True, collapse=False, marginHeight=10, marginWidth=10, parent='skin_main_cl')
        cmds.rowLayout('skin_copy_rl', numberOfColumns=3, columnWidth3=(90, 90, 150), adjustableColumn=2, columnAlign=(1, 'right'), columnAttach=[(1, 'both', 0), (2, 'both', 0), (3, 'both', 0)], parent='skin_copy_fl')
        cmds.radioCollection('skin_surface_association_rc', parent='skin_copy_rl')
        cmds.radioButton('skin_closest_point_rb', label='closestPoint', annotation='closestPoint', parent='skin_copy_rl')
        cmds.radioButton('skin_uvspace_rb', label='uvSpace', annotation='uvSpace', parent='skin_copy_rl') #uvSpace
        cmds.paneLayout('skin_copy_v2_pl', configuration='vertical2', separatorThickness=2.0, parent='skin_copy_rl')
        cmds.button('skin_copy_one_source_bt', label=self.ar.data.lang['i290_oneSource'], backgroundColor=(0.4, 0.8, 0.9), command=partial(self.ar.skin.copy_skin_from_one_source, None, True), annotation=self.ar.data.lang['i288_copySkinDesc'], parent='skin_copy_v2_pl')
        cmds.button('skin_copy_multi_source_bt', label=f"{self.ar.data.lang['i146_same']} {self.ar.data.lang['m222_name']}", backgroundColor=(0.5, 0.8, 0.9), command=partial(self.ar.skin.copy_skin_same_name, None, True), annotation=self.ar.data.lang['i289_sameNameSkinDesc'], parent='skin_copy_v2_pl')
        cmds.radioCollection('skin_surface_association_rc', edit=True, select='skin_closest_point_rb')
        # skin weights IO
        cmds.frameLayout('skin_weights_io_fl', label='SkinCluster weights IO', collapsable=True, collapse=False, marginHeight=10, marginWidth=10, parent='skin_main_cl')
        cmds.paneLayout('skin_weights_io_v2_pl', configuration='vertical2', separatorThickness=2.0, parent='skin_weights_io_fl')
        cmds.button('skin_weights_export_bt', label=self.ar.data.lang['i164_export'], backgroundColor=(0.4, 0.8, 0.9), command=partial(self.ar.skin.io_skin_weights_by_dialog, True), annotation=self.ar.data.lang['i266_selected'], parent='skin_weights_io_v2_pl')
        cmds.button('skin_weights_import_bt', label=self.ar.data.lang['i196_import'], backgroundColor=(0.5, 0.8, 0.9), command=partial(self.ar.skin.io_skin_weights_by_dialog, False), annotation=self.ar.data.lang['i266_selected'], parent='skin_weights_io_v2_pl')
        # edit formLayout in order to get a good scalable window:
        cmds.formLayout('skinning_tab', edit=True,
                        attachForm=[('skin_main_sl', 'top', 20),
                                    ('skin_main_sl', 'left', 5),
                                    ('skin_main_sl', 'right', 5),
                                    ('skin_main_sl', 'bottom', 5)
                                    ]
                        )
        

    def create_controllers_layout(self):
        cmds.formLayout('controllers_tab', numberOfDivisions=100, parent='main_tab')
        cmds.scrollLayout('ctr_main_sl', parent='controllers_tab')
        cmds.columnLayout('ctr_main_cl', adjustableColumn=True, rowSpacing=10, parent='ctr_main_sl')
        # controller color
        cmds.frameLayout('ctr_color_fl', label=self.ar.data.lang['m047_colorOver'], collapsable=True, collapse=False, marginHeight=10, marginWidth=10, parent='ctr_main_cl')
        cmds.tabLayout('ctr_color_tab', innerMarginWidth=5, innerMarginHeight=5, parent='ctr_color_fl')
        # color index
        cmds.gridLayout('ctr_color_index_gl', numberOfColumns=16, cellWidthHeight=(20, 20), parent='ctr_color_tab')
        # creating color buttons
        for color_index, color_values in enumerate(self.ar.ctrls.get_colors()):
            cmds.button(f"index_color_{color_index}_bt", label=str(color_index), backgroundColor=(color_values[0], color_values[1], color_values[2]), command=partial(self.ar.ctrls.color_shape, color=color_index), parent='ctr_color_index_gl')
        # RGB layout:
        cmds.columnLayout('ctr_color_rgb_cl', adjustableColumn=True, columnAlign='left', rowSpacing=10, parent='ctr_color_tab')
        cmds.separator(height=10, style='none', parent='ctr_color_rgb_cl')
        cmds.colorSliderGrp('ctr_color_rgb_csg', label='Color', columnAlign3=('right', 'left', 'left'), columnWidth3=(30, 60, 50), columnOffset3=(10, 10, 10), rgbValue=(0, 0, 0), changeCommand=partial(self.ar.ctrls.set_color_rgb_by_ui, slider='ctr_color_rgb_csg'), parent='ctr_color_rgb_cl')
        cmds.button('ctr_remove_override_color_bt', label=self.ar.data.lang['i046_remove'], command=self.ar.ctrls.remove_color, parent='ctr_color_rgb_cl')
        # outliner layout:
        cmds.columnLayout('ctr_color_outliner_cl', adjustableColumn=True, columnAlign='left', rowSpacing=10, parent='ctr_color_tab')
        cmds.separator(height=10, style='none', parent='ctr_color_outliner_cl')
        cmds.colorSliderGrp('ctr_color_outliner_csg', label='Outliner', columnAlign3=('right', 'left', 'left'), columnWidth3=(45, 60, 50), columnOffset3=(10, 10, 10), rgbValue=(0, 0, 0), changeCommand=partial(self.ar.ctrls.set_color_outliner_by_ui, slider='ctr_color_outliner_csg'), parent='ctr_color_outliner_cl')
        cmds.button('ctr_remove_outliner_color_bt', label=self.ar.data.lang['i046_remove'], command=self.ar.ctrls.remove_color, parent='ctr_color_outliner_cl')
        # renaming color tabLayouts:
        cmds.tabLayout('ctr_color_tab', edit=True, tabLabel=(('ctr_color_index_gl', 'Index'), ('ctr_color_rgb_cl', 'RGB'), ('ctr_color_outliner_cl', 'Outliner')))
        # setup controller
        cmds.frameLayout('ctr_default_value_fl', label=self.ar.data.lang['i270_defaultValues'], collapsable=True, collapse=False, marginHeight=10, marginWidth=10, parent='ctr_main_cl')
        cmds.paneLayout('ctr_default_value_v3_pl', configuration='vertical3', separatorThickness=2.0, parent='ctr_default_value_fl')
        cmds.button('ctr_reset_to_default_value_bt', label=self.ar.data.lang['i271_reset'], backgroundColor=(1.0, 0.9, 0.6), height=30, command=partial(self.ar.ctrls.setup_default_values, True), parent='ctr_default_value_v3_pl')
        cmds.button('ctr_set_default_value_bt', label=self.ar.data.lang['i272_set'], backgroundColor=(1.0, 0.8, 0.5), height=30, command=partial(self.ar.ctrls.setup_default_values, False), parent='ctr_default_value_v3_pl')
        cmds.button('ctr_setup_default_value_bt', label=self.ar.data.lang['i274_editor'], backgroundColor=(1.0, 0.6, 0.4), height=30, command=self.ar.value_editor_ui.create_ui, parent='ctr_default_value_v3_pl')
        # create dontroller
        cmds.frameLayout('ctr_create_fl', label=self.ar.data.lang['i114_createControl'], collapsable=True, collapse=False, marginWidth=10, marginHeight=10, parent='ctr_main_cl')
        cmds.frameLayout('ctr_create_options_fl', label=self.ar.data.lang['i002_options'], collapsable=True, collapse=True, marginWidth=10, parent='ctr_create_fl')
        cmds.columnLayout('ctr_create_options_cl', adjustableColumn=True, width=50, rowSpacing=5, parent='ctr_create_options_fl')
        cmds.textFieldGrp('ctr_name_tfg', text='', label=self.ar.data.lang['i101_customName'], columnAlign2=('right', 'left'), adjustableColumn2=2, columnAttach=((1, 'right', 5), (2, 'left', 5)), parent='ctr_create_options_cl')
        cmds.radioButtonGrp('ctr_action_rgb', label=self.ar.data.lang['i109_action'], labelArray3=[self.ar.data.lang['i108_newController'], self.ar.data.lang['i107_addShape'], self.ar.data.lang['i102_replaceShape']], vertical=True, numberOfRadioButtons=3, parent='ctr_create_options_cl')
        cmds.radioButtonGrp('ctr_action_rgb', edit=True, select=1) #new controller
        cmds.radioButtonGrp('ctr_degree_rgb', label=self.ar.data.lang['i103_degree'], labelArray2=[self.ar.data.lang['i104_linear'], self.ar.data.lang['i105_cubic']], vertical=True, numberOfRadioButtons=2, parent='ctr_create_options_cl')
        cmds.radioButtonGrp('ctr_degree_rgb', edit=True, select=1) #linear
        cmds.floatSliderGrp('ctr_size_fsg', label=self.ar.data.lang['i115_size'], field=True, minValue=0.01, maxValue=10.0, fieldMinValue=0, fieldMaxValue=100.0, precision=2, value=1.0, parent='ctr_create_options_cl')
        cmds.optionMenuGrp('ctr_direction_omg', label=self.ar.data.lang['i106_direction'], parent='ctr_create_options_cl')
        cmds.menuItem('ctr_direction_X_neg_mi', label='-X')#, parent='ctr_direction_omg')
        cmds.menuItem('ctr_direction_X_pos_mi', label='+X')#, parent='ctr_direction_omg')
        cmds.menuItem('ctr_direction_Y_neg_mi', label='-Y')#, parent='ctr_direction_omg')
        cmds.menuItem('ctr_direction_Y_pos_mi', label='+Y')#, parent='ctr_direction_omg')
        cmds.menuItem('ctr_direction_Z_neg_mi', label='-Z')#, parent='ctr_direction_omg')
        cmds.menuItem('ctr_direction_Z_pos_mi', label='+Z')#, parent='ctr_direction_omg')
        cmds.optionMenuGrp('ctr_direction_omg', edit=True, value='+Y')
        # curve shapes
        cmds.frameLayout('ctr_shapes_fl', label=self.ar.data.lang['i100_curveShapes'], collapsable=True, collapse=True, parent='ctr_create_fl')
        cmds.gridLayout('ctr_simple_module_gl', numberOfColumns=8, cellWidthHeight=(40, 50), backgroundColor=(0.3, 0.3, 0.3), parent='ctr_shapes_fl')
        # -> ctr_simple_module_gl here we'll populate the control module layout with the items from Controllers folder:
        cmds.frameLayout('ctr_combined_shapes_fl', label=self.ar.data.lang['i118_combinedShapes'], collapsable=True, collapse=True, parent='ctr_create_fl')
        cmds.gridLayout('ctr_combined_module_gl', numberOfColumns=8, cellWidthHeight=(40, 50), backgroundColor=(0.3, 0.3, 0.3), parent='ctr_combined_shapes_fl')
        # -> ctr_combined_module_gl here we'll populate the control module layout with the items from Controllers folder:
        # edit seleted controller
        cmds.frameLayout('ctr_edit_selected_fl', label=f"{self.ar.data.lang['i011_editSelected']} {self.ar.data.lang['i111_controller']}", collapsable=True, collapse=True, marginHeight=10, marginWidth=10, parent='ctr_main_cl')
        cmds.paneLayout('ctr_edit_selected_v3_pl', configuration='vertical3', separatorThickness=2.0, parent='ctr_edit_selected_fl')
        cmds.button('ctr_add_shape_bt', label=self.ar.data.lang['i113_addShapes'], backgroundColor=(1.0, 0.6, 0.7), command=partial(self.ar.ctrls.transfer_shape, False, False), parent='ctr_edit_selected_v3_pl')
        cmds.button('ctr_copy_shape_bt', label=self.ar.data.lang['i112_copyShapes'], backgroundColor=(1.0, 0.6, 0.5), command=partial(self.ar.ctrls.transfer_shape, False, True), parent='ctr_edit_selected_v3_pl')
        cmds.button('ctr_replace_shape_bt', label=self.ar.data.lang['i110_transferShapes'], backgroundColor=(1.0, 0.6, 0.3), command=partial(self.ar.ctrls.transfer_shape, True, True), parent='ctr_edit_selected_v3_pl')
        cmds.paneLayout('ctr_edit_selected_v2_pl', configuration='vertical2', separatorThickness=2.0, parent='ctr_edit_selected_fl')
        cmds.button('ctr_reset_curve_bt', label=self.ar.data.lang['i121_resetCurve'], backgroundColor=(1.0, 0.7, 0.3), height=30, command=partial(self.ar.ctrls.reset_curve), parent='ctr_edit_selected_v2_pl')
        cmds.button('ctr_change_degree_bt', label=self.ar.data.lang['i120_changeDegree'], backgroundColor=(1.0, 0.8, 0.4), height=30, command=partial(self.ar.ctrls.reset_curve, True), parent='ctr_edit_selected_v2_pl')
        cmds.button('ctr_zero_out_grp_bt', label=self.ar.data.lang['i116_zeroOut'], backgroundColor=(0.8, 0.8, 0.8), height=30, command=self.ar.utils.create_zero_out, parent='ctr_edit_selected_fl')
        cmds.button('ctr_select_all_bt', label=self.ar.data.lang['i291_selectAllControls'], backgroundColor=(0.9, 1.0, 0.6), height=30, command=partial(self.ar.ctrls.select_all_controllers), parent='ctr_edit_selected_fl')
        # calibration controllers
        cmds.frameLayout('ctr_calibration_fl', label=self.ar.data.lang['i193_calibration'], collapsable=True, collapse=True, marginHeight=10, marginWidth=10, parent='ctr_main_cl')
        cmds.paneLayout('ctr_calibration_v2_pl', configuration='vertical2', separatorThickness=2.0, parent='ctr_calibration_fl')
        cmds.button('ctr_transfer_calibration_bt', label=self.ar.data.lang['i194_transfer'], backgroundColor=(0.5, 1.0, 1.0), height=30, command=self.ar.ctrls.transfer_calibration, parent='ctr_calibration_v2_pl')
        cmds.button('ctr_import_calibration_bt', label=self.ar.data.lang['i196_import'], backgroundColor=(0.5, 0.8, 1.0), height=30, command=self.ar.ctrls.import_calibration, parent='ctr_calibration_v2_pl')
        # mirror calibration
        cmds.frameLayout('ctr_mirror_calibration_fl', label=f"{self.ar.data.lang['m010_mirror']} {self.ar.data.lang['i193_calibration']}", collapsable=True, collapse=True, marginHeight=10, marginWidth=10, parent='ctr_calibration_fl')
        cmds.rowColumnLayout('ctr_mirror_calibration_rcl', numberOfColumns=6, columnWidth=[(1, 60), (2, 40), (3, 40), (4, 40), (5, 40), (6, 70)], columnAlign=[(1, 'left'), (2, 'right'), (3, 'left'), (4, 'right'), (5, 'left'), (6, 'right')], columnAttach=[(1, 'both', 2), (2, 'both', 2), (3, 'both', 2), (4, 'both', 2), (5, 'both', 2), (6, 'both', 20)], parent='ctr_calibration_fl')
        cmds.text('ctr_mirror_calibration_prefix_txt', label=self.ar.data.lang['i144_prefix'], parent='ctr_mirror_calibration_rcl')
        cmds.text('ctr_mirror_calibration_from_prefix_txt', label=self.ar.data.lang['i036_from'], parent='ctr_mirror_calibration_rcl')
        cmds.textField('ctr_mirror_calibration_from_prefix_tf', text=f"{self.ar.data.lang['p002_left']}_", parent='ctr_mirror_calibration_rcl')
        cmds.text('ctr_mirror_calibration_to_prefix_txt', label=self.ar.data.lang['i037_to'], parent='ctr_mirror_calibration_rcl')
        cmds.textField('ctr_mirror_calibration_to_prefix_tf', text=f"{self.ar.data.lang['p003_right']}_", parent='ctr_mirror_calibration_rcl')
        cmds.button('ctr_mirror_calibration_bt', label=self.ar.data.lang['m010_mirror'], backgroundColor=(0.5, 0.7, 1.0), height=30, width=70, command=self.ar.ctrls.mirror_calibration, parent='ctr_mirror_calibration_rcl')
        # control shape IO
        cmds.frameLayout('ctr_shape_io_fl', label=f"{self.ar.data.lang['m067_shape']} {self.ar.data.lang['i199_io']}", collapsable=True, collapse=False, marginHeight=10, marginWidth=10, parent='ctr_main_cl')
        cmds.paneLayout('ctr_shape_io_v4_pl', configuration='vertical4', separatorThickness=2.0, parent='ctr_shape_io_fl')
        cmds.button('ctr_shape_io_export_bt', label=self.ar.data.lang['i164_export'], backgroundColor=(1.0, 0.8, 0.8), height=30, command=self.ar.ctrls.export_shape, parent='ctr_shape_io_v4_pl')
        cmds.button('ctr_shape_io_import_bt', label=self.ar.data.lang['i196_import'], backgroundColor=(1.0, 0.9, 0.9), height=30, command=self.ar.ctrls.import_shape, parent='ctr_shape_io_v4_pl')
        # mirror control shape
        cmds.frameLayout('ctr_mirror_shape_fl', label=f"{self.ar.data.lang['m010_mirror']} {self.ar.data.lang['m067_shape']}", collapsable=True, collapse=False, marginHeight=10, marginWidth=10, parent='ctr_shape_io_fl')
        cmds.rowColumnLayout('ctr_mirror_shape_rcl', numberOfColumns=6, columnWidth=[(1, 60), (2, 40), (3, 40), (4, 40), (5, 40), (6, 70)], columnAlign=[(1, 'left'), (2, 'right'), (3, 'left'), (4, 'right'), (5, 'left'), (6, 'right')], columnAttach=[(1, 'both', 2), (2, 'both', 2), (3, 'both', 2), (4, 'both', 2), (5, 'both', 2), (6, 'both', 20)], parent='ctr_shape_io_fl')
        cmds.optionMenu('ctr_mirror_shape_axis_om', label='', parent='ctr_mirror_shape_rcl')
        for x in self.ar.data.axes:
            cmds.menuItem(f"ctr_mirror_axis_{x}_mi", label=x, parent='ctr_mirror_shape_axis_om')
        cmds.text('ctr_mirror_shape_from_prefix_txt', label=self.ar.data.lang['i036_from'], parent='ctr_mirror_shape_rcl')
        cmds.textField('ctr_mirror_shape_from_prefix_tf', text=f"{self.ar.data.lang['p002_left']}_", parent='ctr_mirror_shape_rcl')
        cmds.text('ctr_mirror_shape_to_prefix_txt', label=self.ar.data.lang['i037_to'], parent='ctr_mirror_shape_rcl')
        cmds.textField('ctr_mirror_shape_to_prefix_tf', text=f"{self.ar.data.lang['p003_right']}_", parent='ctr_mirror_shape_rcl')
        cmds.button('ctr_mirror_shape_bt', label=self.ar.data.lang['m010_mirror'], backgroundColor=(1.0, 0.5, 0.5), height=30, width=70, command=self.ar.ctrls.reset_mirror_shape, parent='ctr_mirror_shape_rcl')
        # edit formLayout in order to get a good scalable window:
        cmds.formLayout('controllers_tab', edit=True,
                        attachForm=[('ctr_main_sl', 'top', 20), ('ctr_main_sl', 'left', 5), ('ctr_main_sl', 'right', 5), ('ctr_main_sl', 'bottom', 5)]
                        )


    def create_tools_layout(self):
        cmds.formLayout('tools_tab', numberOfDivisions=100, parent='main_tab')
        cmds.scrollLayout('tools_sl', parent='tools_tab')
        cmds.columnLayout('tools_module_cl', adjustableColumn=True, rowSpacing=3, parent='tools_sl')
        # -> tools_module_cl it will be filled further...
        cmds.formLayout('tools_tab', edit=True,
                        attachForm=[('tools_sl', 'top', 20), ('tools_sl', 'left', 5), ('tools_sl', 'right', 5), ('tools_sl', 'bottom', 5)]
                        )


    def create_validator_layout(self):
        cmds.formLayout('validator_tab', numberOfDivisions=100, parent='main_tab')
        cmds.scrollLayout('validator_sl', parent='validator_tab')
        cmds.columnLayout('validator_cl', adjustableColumn=True, rowSpacing=3, parent='validator_sl')
        # validators
        self.create_check_layout('i208_checkin', self.ar.data.lib[self.ar.data.checkin_folder]['instances'], 'validator_cl')
        self.create_check_layout('i209_checkout', self.ar.data.lib[self.ar.data.checkout_folder]['instances'], 'validator_cl', selected=True)
        self.create_check_layout('i368_prepare_anim', self.ar.data.lib[self.ar.data.prepare_anim_folder]['instances'], 'validator_cl', selected=True)
        if self.ar.data.checkaddon_folder:
            self.create_check_layout('i212_addOns', self.ar.data.lib[self.ar.data.checkaddon_folder]['instances'], 'validator_cl', False, selected=True)
        if self.ar.data.checkfinishing_folder:
            self.create_check_layout('i354_finishing', self.ar.data.lib[self.ar.data.checkfinishing_folder]['instances'], 'validator_cl', False, selected=True)
        # publisher
        cmds.columnLayout('validator_footer_cl', adjustableColumn=True, parent='validator_tab')
        cmds.separator(style='none', height=3, parent='validator_footer_cl')
        cmds.button('validator_publisher_bt', label=self.ar.data.lang['m046_publisher'], backgroundColor=(0.75, 0.75, 0.75), height=40, command=self.ar.publish_ui.create_ui, parent='validator_footer_cl')
        cmds.separator(style='none', height=5, parent='validator_footer_cl')
        # edit formLayout in order to get a good scalable window:
        cmds.formLayout('validator_tab', edit=True,
                        attachForm=[('validator_sl', 'top', 20), ('validator_sl', 'left', 5), ('validator_sl', 'right', 5), ('validator_sl', 'bottom', 60), ('validator_footer_cl', 'left', 5), ('validator_footer_cl', 'right', 5), ('validator_footer_cl', 'bottom', 5)],
                        attachNone=[('validator_footer_cl', 'top')]
                        )


    def create_rebuilder_layout(self):
        cmds.formLayout('rebuilder_tab', numberOfDivisions=100, parent='main_tab')
        # project pipeline asset
        cmds.columnLayout('asset_main_cl', adjustableColumn=False, parent='rebuilder_tab')
        cmds.frameLayout('asset_fl', label=self.ar.data.lang['i303_asset'], collapsable=True, collapse=False, width=370, parent='asset_main_cl')
        cmds.textFieldGrp('asset_maya_project_tfg', label=f"Maya {self.ar.data.lang['i301_project']}:", text=self.ar.pipeliner.pipe_data['mayaProject'], editable=False, adjustableColumn=2, columnWidth=[(1, 80), (2, 120)], parent='asset_fl')
        cmds.textFieldGrp('asset_pipeline_tfg', label='Pipeline:', text=self.ar.pipeliner.pipe_data['projectPath'], editable=False, adjustableColumn=2, columnWidth=[(1, 80), (2, 120)], parent='asset_fl')
        cmds.textFieldGrp('asset_name_tfg', label=f"{self.ar.data.lang['i303_asset']}:", text=self.ar.pipeliner.pipe_data['assetName'], editable=False, adjustableColumn=2, columnWidth=[(1, 80), (2, 120)], parent='asset_fl')
        # asset buttons
        cmds.rowColumnLayout('asset_buttons_rcl', numberOfColumns=5, columnAlign=[(1, 'left'), (2, 'left'), (3, 'left'), (4, 'left'), (5, 'left')], columnAttach=[(1, 'left', 10), (2, 'left', 10), (3, 'left', 10), (4, 'left', 10), (5, 'left', 10)], parent='asset_fl')
        cmds.button('asset_save_version_bt', label=f"{self.ar.data.lang['i222_save']} {self.ar.data.lang['m205_version']}", command=self.ar.pipeline_ui.save_version_ui, parent='asset_buttons_rcl')
        cmds.button('asset_load_bt', label=self.ar.data.lang['i187_load'], command=self.ar.pipeliner.load_asset, parent='asset_buttons_rcl')
        cmds.button('asset_new_bt', label=self.ar.data.lang['i304_new'], command=self.ar.pipeline_ui.create_new_asset_ui, parent='asset_buttons_rcl')
        cmds.button('asset_open_folder_bt', label=f"{self.ar.data.lang['c108_open']} {self.ar.data.lang['i298_folder']}", command=partial(self.ar.packager.open_folder, self.ar.pipeliner.pipe_data['projectPath']), parent='asset_buttons_rcl')
        cmds.button('asset_replace_data_bt', label=f"{self.ar.data.lang['m219_replace']} {self.ar.data.dp_data}", command=partial(self.ar.pipeliner.load_asset, mode=1), parent='asset_buttons_rcl')
        cmds.separator(style='in', height=20, width=370, parent='asset_main_cl')
        # processes
        cmds.rowColumnLayout('processes_rcl', adjustableColumn=1, numberOfColumns=2, columnAlign=[(1, 'left'), (2, 'right')], columnWidth=[(1, 360), (2, 17)], columnAttach=[(1, 'both', 10), (2, 'right', 10)], parent='rebuilder_tab')
        cmds.text('processes_io_txt', label=f"{self.ar.data.lang['i292_processes'].upper()} IO", font='boldLabelFont', parent='processes_rcl')
        cmds.iconTextButton('rebuilder_tri_collapse_itb', image=self.ar.data.icon['tri_right'], annotation=self.ar.data.lang['i348_triangleIconAnn'], command=partial(self.ar.ui_manager.collapse_all_fl, 'rebuilder_tri_collapse_itb', 1), width=17, height=17, style='iconOnly', align='right', parent='processes_rcl')
        cmds.scrollLayout('rebuilder_main_sl', parent='rebuilder_tab')
        cmds.columnLayout('rebuilder_cl', adjustableColumn=True, rowSpacing=3, parent='rebuilder_main_sl')
        # -> rebuilder_cl it will be filled futher...
        cmds.separator(style='none', parent='rebuilder_cl')
        # -> these formLayouts will be filled futher...
        cmds.frameLayout('rebuilder_start_fl', label=self.ar.data.lang['c110_start'].upper(), collapsable=True, collapse=True, backgroundShade=True, marginHeight=10, marginWidth=10, width=360, parent='rebuilder_cl')
        cmds.frameLayout('rebuilder_source_fl', label=self.ar.data.lang['i331_source'].upper(), collapsable=True, collapse=True, backgroundShade=True, marginHeight=10, marginWidth=10, width=360, parent='rebuilder_cl')
        cmds.frameLayout('rebuilder_setup_fl', label=self.ar.data.lang['i332_setup'].upper(), collapsable=True, collapse=True, backgroundShade=True, marginHeight=10, marginWidth=10, width=360, parent='rebuilder_cl')
        cmds.frameLayout('rebuilder_deforming_fl', label=self.ar.data.lang['i333_deforming'].upper(), collapsable=True, collapse=True, backgroundShade=True, marginHeight=10, marginWidth=10, width=360, parent='rebuilder_cl')
        cmds.frameLayout('rebuilder_custom_fl', label=self.ar.data.lang['i334_custom'].upper(), collapsable=True, collapse=True, backgroundShade=True, marginHeight=10, marginWidth=10, width=360, parent='rebuilder_cl')
        cmds.separator(style='none', parent='rebuilder_cl')
        # rebuilder
        cmds.columnLayout('rebuilder_footer_cl', adjustableColumn=False, parent='rebuilder_tab')
        cmds.separator(style='in', height=20, width=370, parent='rebuilder_footer_cl')
        cmds.checkBox('rebuilder_select_all_cb', label=f"{self.ar.data.lang['m004_select']} {self.ar.data.lang['i211_all']} {self.ar.data.lang['i292_processes'].lower()}", value=True, changeCommand=partial(self.ar.ui_manager.change_active_modules, self.ar.config.get_rebuilder_instances()), parent='rebuilder_footer_cl')
        cmds.separator(style='none', height=10, parent='rebuilder_footer_cl')
        cmds.paneLayout('rebuilder_selected_pl', configuration='vertical2', separatorThickness=7.0, width=370, parent='rebuilder_footer_cl')
        cmds.button('rebuilder_split_data_bt', label=self.ar.data.lang['r002_splitData'].upper(), command=partial(self.ar.ui_manager.run_selected_actions, self.ar.config.get_rebuilder_instances(), True, True, action_type='r000_rebuilder'), parent='rebuilder_selected_pl')
        cmds.button('rebuilder_rebuild_bt', label=self.ar.data.lang['r001_rebuild'].upper(), command=partial(self.ar.ui_manager.run_selected_actions, self.ar.config.get_rebuilder_instances(), False, True, action_type='r000_rebuilder'), parent='rebuilder_selected_pl')
        cmds.separator(style='none', height=10, parent='rebuilder_footer_cl')
        # edit formLayout in order to get a good scalable window:
        cmds.formLayout('rebuilder_tab', edit=True,
                        attachForm=[('rebuilder_main_sl', 'left', 5), ('rebuilder_main_sl', 'right', 5), ('rebuilder_main_sl', 'bottom', 80), 
                                    ('asset_main_cl', 'left', 5), ('asset_main_cl', 'right', 5), ('asset_main_cl', 'top', 15),
                                    ('rebuilder_footer_cl', 'left', 5), ('rebuilder_footer_cl', 'right', 5), ('rebuilder_footer_cl', 'bottom', 5)],
                        attachControl=[('rebuilder_main_sl', 'top', 10, 'processes_rcl'), ('processes_rcl', 'top', 10, 'asset_main_cl')],
                        attachNone=[('rebuilder_footer_cl', 'top')]
                        )


    def create_check_layout(self, name, instances, layout, visible=True, selected=False):
        cmds.frameLayout(f"{name}_fl", label=self.ar.data.lang[name].upper(), collapsable=True, collapse=False, backgroundShade=True, marginHeight=10, marginWidth=10, visible=visible, parent=layout)
        cmds.columnLayout(f"{name}_module_cl", adjustableColumn=True, parent=f"{name}_fl") #rowSpacing=3
        # it'll be filled further...
        cmds.separator(style='none', parent=f"{name}_fl")
        cmds.checkBox(f"{name}_select_all_cb", label=f"{self.ar.data.lang['m004_select']} {self.ar.data.lang['i211_all']} {self.ar.data.lang[name]}", value=selected, changeCommand=partial(self.ar.ui_manager.change_active_modules, instances), parent=f"{name}_fl")
        cmds.paneLayout(f"{name}_select_v2_pl", configuration='vertical2', separatorThickness=7.0, parent=f"{name}_fl")
        cmds.button(f"{name}_verify_all_bt", label=self.ar.data.lang['i210_verify'].upper(), command=partial(self.ar.ui_manager.run_selected_actions, instances, True, True), parent=f"{name}_select_v2_pl")
        cmds.button(f"{name}_fix_all_bt", label=self.ar.data.lang['c052_fix'].upper(), command=partial(self.ar.ui_manager.run_selected_actions, instances, False, True), parent=f"{name}_select_v2_pl")
        cmds.separator(height=30, parent=f"{name}_fl")


    def skin_from_ui(self, mode=None, *args):
        """ Skin the geometries using the given joints, reading from UI the selected items of the textScrollLists or getting all items if nothing is selected.
        """
        log_win = cmds.checkBox('skin_log_win_cb', query=True, value=True)
        # get joints to be skinned:
        joints_from_ui = cmds.textScrollList('skin_joint_tsl', query=True, selectItem=True)
        if not joints_from_ui:
            joints_from_ui = cmds.textScrollList('skin_joint_tsl', query=True, allItems=True)
        # check if all items in joints exists, then if not, show dialog box to skinWithoutNotExisting or Cancel
        joints, no_exist_joints = [], []
        if joints_from_ui:
            for item in joints_from_ui:
                if cmds.objExists(item):
                    joints.append(item)
                else:
                    no_exist_joints.append(item)
        if no_exist_joints:
            no_exists_joints_message = f"{self.ar.data.lang['i069_notSkinJoint']}\n\n{', '.join(str(no_exist_joint) for no_exist_joint in no_exist_joints)}\n\n{self.ar.data.lang['i070_continueSkin']}"
            yes_bt = self.ar.data.lang['i071_yes']
            no_bt = self.ar.data.lang['i072_no']
            confirm_skinning = cmds.confirmDialog(title='Confirm Skinning', message=no_exists_joints_message, button=[yes_bt,no_bt], defaultButton=yes_bt, cancelButton=no_bt, dismissString=no_bt)
            if confirm_skinning == no_bt:
                joints = None
        # get geometries to be skinned:
        geos = cmds.textScrollList('skin_geo_tcl', query=True, selectItem=True)
        if not geos:
            geos = cmds.textScrollList('skin_geo_tcl', query=True, allItems=True)
        self.ar.skin.run_skinning(geos, joints, mode, log_win)


    def get_by_uvs_from_ui(self):
        """ Read the radioCollection, verify its annotation and return True if found selected uvSpace.
        """
        return cmds.radioButton(cmds.radioCollection('skin_surface_association_rc', query=True, select=True), query=True, annotation=True) == 'uvSpace'
