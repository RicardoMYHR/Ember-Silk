"""UE 5.6 Python. This file only defines functions. See the accompanying guide."""
import unreal as u
import json
from pathlib import Path
PALETTE=json.loads(Path(__file__).with_name('Palette.json').read_text(encoding='utf8'))
DEST='/Game/EmberVeilSilk'
tools=u.AssetToolsHelpers.get_asset_tools()
assets=u.EditorAssetLibrary
ed=u.MaterialEditingLibrary

def existing(path,cls):
    if not assets.does_asset_exist(path):return None
    item=assets.load_asset(path)
    if not isinstance(item,cls):raise RuntimeError('Name conflict: '+path)
    return item

def master():
    name='M_ES_Surface'
    folder=DEST+'/Materials'
    mat=existing(folder+'/'+name,u.Material)
    if mat:return mat
    mat=tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    mat.set_editor_property('two_sided',True)
    usage=next(x for x in dir(u.MaterialUsage) if 'GEOMETRY' in x and 'CACHE' in x)
    ed.set_material_usage(mat,getattr(u.MaterialUsage,usage))
    def param(label,default,x,y):
        vector=isinstance(default,tuple)
        typ=u.MaterialExpressionVectorParameter if vector else u.MaterialExpressionScalarParameter
        node=ed.create_material_expression(mat,typ,x,y)
        node.set_editor_property('parameter_name',label)
        node.set_editor_property('default_value',u.LinearColor(*default) if vector else default)
        node.set_editor_property('group','Ember Silk')
        return node
    base=param('Tint',(.58,.56,.53,1.),-570,-330)
    metal=param('Metallic',.08,-570,-60)
    rough=param('Roughness',.38,-570,125)
    color=param('Glow Color',(1.,.002,.001,1.),-780,356)
    strength=param('Glow Strength',0.,-780,620)
    product=ed.create_material_expression(mat,u.MaterialExpressionMultiply,-390,414)
    assert ed.connect_material_expressions(color,'',product,'A')
    assert ed.connect_material_expressions(strength,'',product,'B')
    for node,key in [(base,'BASE_COLOR'),(metal,'METALLIC'),(rough,'ROUGHNESS'),(product,'EMISSIVE_COLOR')]:
        assert ed.connect_material_property(node,'',getattr(u.MaterialProperty,'MP_'+key))
    ed.recompile_material(mat)
    assert assets.save_loaded_asset(mat,False)
    return mat

def instance(slot,parent):
    name='MI_'+slot[2:] if slot.startswith('M_') else 'MI_ES_'+slot
    folder=DEST+'/Materials'
    mi=existing(folder+'/'+name,u.MaterialInstanceConstant)
    if mi:return mi
    data=PALETTE[slot]
    mi=tools.create_asset(name,folder,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
    ed.set_material_instance_parent(mi,parent)
    for key,src in [('Tint','Base Color'),('Glow Color','Emission Color')]:
        ed.set_material_instance_vector_parameter_value(mi,key,u.LinearColor(*data[src]))
    for key,src in [('Metallic','Metallic'),('Roughness','Roughness'),('Glow Strength','Emission Strength')]:
        ed.set_material_instance_scalar_parameter_value(mi,key,data[src])
    ed.update_material_instance(mi)
    assert assets.save_loaded_asset(mi,False)
    return mi

def palette():
    parent=master()
    return {name:instance(name,parent) for name in PALETTE}

def import_cache(filepath,first=1,last=0):
    """Create a new cache; existing packages are never replaced."""
    path=Path(filepath).resolve()
    if not path.is_file() or path.suffix.lower()!='.abc':raise FileNotFoundError(str(path))
    if not all(x.isascii() and (x.isalnum() or x=='_') for x in path.stem):
        raise ValueError('Use an ASCII file name with digits, letters or underscores.')
    folder=DEST+'/Caches'
    if assets.does_asset_exist(folder+'/'+path.stem):raise FileExistsError(path.stem)
    settings=u.AbcImportSettings()
    settings.import_type=u.AlembicImportType.GEOMETRY_CACHE
    settings.material_settings.create_materials=False
    settings.material_settings.find_materials=False
    settings.geometry_cache_settings.flatten_tracks=True
    settings.normal_generation_settings.recompute_normals=True
    settings.sampling_settings.frame_start=first
    settings.sampling_settings.frame_end=last
    task=u.AssetImportTask()
    task.filename=str(path).replace(chr(92),'/')
    task.destination_path=folder
    task.automated=True
    task.save=False
    task.replace_existing=False
    task.options=settings
    tools.import_asset_tasks([task])
    cache=next((o for o in task.get_objects() if isinstance(o,u.GeometryCache)),None)
    if not cache:raise RuntimeError('No cache was created. Check the Alembic importer and ensure the first sample is nonempty.')
    if last>first and int(cache.end_frame)-int(cache.start_frame)!=last-first:
        raise RuntimeError(f'Expected {last-first+1} samples. UE read {cache.end_frame-cache.start_frame+1}. Check the frame range and whether the mesh track name changes during the animation.')
    slots=[str(n) for n in cache.get_editor_property('material_slot_names')]
    u.log('ES | '+str((cache.get_name(),cache.start_frame,cache.end_frame,slots)))
    if not slots:raise RuntimeError('No Face Sets imported.')
    parent=master()
    mats=list(cache.get_editor_property('materials'))
    mapped=[]
    for i,name in enumerate(slots):
        known=next((n for n in PALETTE if n==name or name.startswith(n+'_')),None)
        if known:mapped.append(instance(known,parent))
        else:
            u.log_warning('ES | Assign original material for '+name)
            mapped.append(mats[i] if i<len(mats) else None)
    cache.set_editor_property('materials',mapped)
    assert assets.save_loaded_asset(cache,False)
    c=u.GeometryCacheComponent()
    c.set_geometry_cache(cache)
    u.log('ES | duration '+str(c.get_duration())+' count '+str(len(mapped)))
    return cache

