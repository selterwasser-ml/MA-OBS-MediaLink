return function(A,c,main,cueobject,commands,variables)
    local old_tracking=c.tracking
    local function reset()
        if A.state.running then A.stop('Aus') end
        A.clearvar('SENDER');A.clearvar('HEARTBEAT')
        main.children={};main.current=nil;c.tracking=1
        variables.MAOBS_ML31_CONFIG=A.encode(c)
    end
    local function cue(no,note)
        return cueobject(c.main,no,{by_fixtures={[c.fade]={},[77]={Dimmer={{absolute_value=123}}}}},'Keep cue',note)
    end
    local function read(q) return assert(A.read_cue(c,q)) end
    local function go(q) main.current=q;A.tick(A.state.epoch) end
    local function failure(fn,text)
        local ok,why=pcall(fn);assert(not ok and tostring(why):find(text,1,true),tostring(why))
    end
    reset()
    local before_first=cue(.5,'ordinary note')
    local q={};for i=1,10 do q[i]=cue(i,i==1 and 'OBS:1' or i==4 and 'OBS:2' or nil) end
    q[2].Note='Lighting note remains unchanged'
    q[3][1].data.by_fixtures[c.fade].VideoCrossfade={{fade=3.5},fade=4.5,delay=1.25}
    local plan=A.sync_fades(c)
    assert(#plan.rows==2 and #plan.inherited==8 and #plan.writes==10)
    local e,why=A.read_cue(c,before_first);assert(not e and not why)
    for i=1,10 do
        e=read(q[i]);local first=i<4
        assert(e.scene==(first and 1 or 2) and e.source_number==(first and 1 or 4))
        assert(e.index==(first and 10 or 20))
        assert(e.inherited==(i~=1 and i~=4))
        assert(q[i][1].data.by_fixtures[77].Dimmer[1].absolute_value==123)
    end
    assert(q[2].Note=='Lighting note remains unchanged' and q[3].Note==nil)
    local times=q[3][1].data.by_fixtures[c.fade].VideoCrossfade
    assert(times.fade==4.5 and times.delay==1.25 and times[1].fade==3.5)
    local count=#commands;A.sync_fades(c);assert(#commands==count)
    assert(read(q[2]).signature==read(q[1]).signature and read(q[2]).key==read(q[1]).key)
    -- Input storage order must not affect numbered cue tracking.
    main.children[2],main.children[11]=main.children[11],main.children[2]
    assert(read(q[3]).source_number==1 and read(q[10]).source_number==4)
    main.current=q[1];A.start(c);A.tick(A.state.epoch);assert(A.state.events==1)
    failure(function() A.tracking_ui(c) end,'stoppen')
    go(q[2]);go(q[3]);go(q[1]);assert(A.state.events==1)
    go(q[4]);assert(A.state.events==2)
    go(q[3]);assert(A.state.events==3) -- backwards restores OBS:1
    go(q[9]);assert(A.state.events==4) -- direct Goto restores OBS:2
    go(q[7]);assert(A.state.events==4)
    go(q[2]);assert(A.state.events==5)
    for i=1,100 do A.tick(A.state.epoch) end
    assert(A.state.events==5)
    local mappings=0;for _ in pairs(A.state.map) do mappings=mappings+1 end
    assert(mappings==2,'Inherited cues must share the two anchor revisions')
    A.stop('Aus');main.current=q[3];A.start(c);A.tick(A.state.epoch)
    assert(A.state.events==1 and read(q[3]).scene==1) -- cold start in inherited cue
    A.stop('Aus')
    local inserted=cue(2.5,nil);plan=A.sync_fades(c)
    assert(#plan.rows==2 and read(inserted).source_number==1 and read(inserted).index==10)
    -- An explicit repeated scene still starts a separate section.
    q[6].Note='OBS:2';A.sync_fades(c)
    main.current=q[4];A.start(c);A.tick(A.state.epoch);go(q[6]);assert(A.state.events==2)
    go(q[7]);assert(A.state.events==2);A.stop('Aus')
    -- Removing a note adopts the earlier section and preserves individual times.
    q[4].Note=nil;A.sync_fades(c)
    assert(read(q[5]).scene==1 and read(q[5]).source_number==1)
    assert(times.fade==4.5 and times.delay==1.25)
    q[4].Note='OBS:0';A.sync_fades(c)
    e,why=A.read_cue(c,q[5]);assert(not e and why:find('ungültige',1,true))
    assert(read(q[7]).source_number==6)
    -- OFF cuts the section without changing Notes or requesting a new scene.
    q[4].Note='OBS:OFF';A.sync_fades(c)
    e,why=A.read_cue(c,q[4]);assert(not e and not why)
    e,why=A.read_cue(c,q[5]);assert(not e and not why)
    assert(not q[5][1].data.by_fixtures[c.fade].VideoCrossfade)
    main.current=q[2];A.start(c);A.tick(A.state.epoch);go(q[5]);assert(A.state.events==1)
    go(q[3]);assert(A.state.events==2);A.stop('Aus')
    q[4].Note='OBS:OFFline';e,why=A.read_cue(c,q[4]);assert(not e and why)
    q[4].Note='OBS:OFF';q[1].Note=nil;A.sync_fades(c)
    e,why=A.read_cue(c,q[3]);assert(not e and not why)
    assert(read(q[10]).source_number==6)
    -- Moving the anchor changes inheritance based on its new number only.
    q[6].no=11000;A.sync_fades(c)
    e,why=A.read_cue(c,q[10]);assert(not e and not why)
    -- Tight-anchor reallocation must not allocate positions for intervening cues.
    reset();local a=cue(1,'OBS:1');local b=cue(3,nil);local d=cue(4,'OBS:2')
    a[1].data.by_fixtures[c.fade].VideoCrossfade={{absolute_value=A.raw24(10)}}
    d[1].data.by_fixtures[c.fade].VideoCrossfade={{absolute_value=A.raw24(11)}}
    b[1].data.by_fixtures[c.fade].VideoCrossfade={{absolute_value=A.raw24(10)},fade=7.5}
    cue(2,'OBS:3');plan=A.sync_fades(c)
    assert(plan.rebuilt and #plan.rows==3 and read(b).index==20 and read(d).index==30)
    assert(b[1].data.by_fixtures[c.fade].VideoCrossfade.fade==7.5)
    -- More than 1024 ordinary cues use just two of the logical positions.
    reset();for i=1,1100 do cue(i,i==1 and 'OBS:1' or i==1000 and 'OBS:2' or nil) end
    plan=A.sync_fades(c);assert(#plan.rows==2 and #plan.inherited==1098)
    local items,issues=A.inventory(c);assert(#items==1100 and #issues==0)
    assert(items[999].scene==1 and items[1000].scene==2 and items[1100].source_number==1000)
    -- Legacy behavior remains available and does not copy notes.
    c.tracking=0;variables.MAOBS_ML31_CONFIG=A.encode(c);A.sync_fades(c)
    e,why=A.read_cue(c,main.children[2]);assert(not e and not why)
    assert(main.children[2].Note==nil)
    reset();cue(1,'OBS:1');cue(2,nil);A.sync_fades(c)
    local old_box=MessageBox
    function MessageBox(t)
        return {success=true,result=1,selectors={['01 OBS-Notes']=0}}
    end
    local saved=A.tracking_ui(c);assert(saved.tracking==0)
    assert(variables.MAOBS_ML31_TRACK_DP1_S3==0)
    assert(A.decode(variables.MAOBS_ML31_CONFIG).tracking==0)
    function MessageBox(t) return {success=true,result=0} end
    count=#commands;assert(A.tracking_ui(saved)==saved and #commands==count)
    -- Preferences are restored when configuring another sequence and returning.
    variables.MAOBS_ML31_TRACK_DP1_S4=1
    function MessageBox(t)
        if not t.inputs then return {success=true,result=0} end
        local inputs={};for _,field in ipairs(t.inputs) do inputs[field.name]=field.value end
        inputs['02 Auszulesende Sequenz']='4'
        return {success=true,result=1,inputs=inputs,selectors={['06 Beim Öffnen des Plugins']=3}}
    end
    local other=A.setup(saved);assert(other.main==4 and other.tracking==1)
    function MessageBox(t)
        if not t.inputs then return {success=true,result=0} end
        local inputs={};for _,field in ipairs(t.inputs) do inputs[field.name]=field.value end
        inputs['02 Auszulesende Sequenz']='3'
        return {success=true,result=1,inputs=inputs,selectors={['06 Beim Öffnen des Plugins']=3}}
    end
    local back=A.setup(other);assert(back.main==3 and back.tracking==0)
    -- CONFIG write failure restores the earlier per-sequence preference.
    local old_set=SetVar;local before_config=variables.MAOBS_ML31_CONFIG
    function SetVar(scope,key,value)
        if key=='MAOBS_ML31_CONFIG' then return 0 end
        return old_set(scope,key,value)
    end
    function MessageBox(t) return {success=true,result=1,selectors={['01 OBS-Notes']=1}} end
    failure(function() A.tracking_ui(back) end,'nicht gespeichert')
    assert(variables.MAOBS_ML31_TRACK_DP1_S3==0 and variables.MAOBS_ML31_CONFIG==before_config)
    SetVar=old_set;MessageBox=old_box
    c.tracking=old_tracking;variables.MAOBS_ML31_CONFIG=A.encode(c);main.children={};main.current=nil
    print('PASS: OBS tracking forward/backward/direct/cold Goto, no within-section triggers, shared revisions/positions, IndivFades, insertion/move/removal, OFF/invalid barriers, 1100 cues, opt-in and per-sequence settings rollback')
end
