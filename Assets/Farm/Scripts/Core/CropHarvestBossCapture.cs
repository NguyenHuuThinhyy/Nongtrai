#if UNITY_EDITOR
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using NongTrai;

[InitializeOnLoad]
public static class CropHarvestBossCaptureBootstrap
{
    public static string RequestPath=>Path.GetFullPath(Path.Combine(Application.dataPath,"../Temp/crop-harvest-boss-capture.json"));
    static CropHarvestBossCaptureBootstrap(){EditorApplication.playModeStateChanged+=s=>{if(s==PlayModeStateChange.EnteredPlayMode&&File.Exists(RequestPath))EditorApplication.delayCall+=()=>new GameObject("Boss trailer director").AddComponent<CropHarvestBossCapture>();};}
}
public sealed class CropHarvestBossCapture:MonoBehaviour
{
    [Serializable] public class Request{public string ffmpeg,output;}
    [Serializable] public class Impact{public float time;public string kind;public int health;}
    [Serializable] public class EventList{public List<Impact> events=new List<Impact>();}
    Request request;Camera cam;FarmHud hud;FarmPlayer player;CaveBoss boss;Vector3 home,focus;
    RenderTexture rt;Texture2D pixels;System.Diagnostics.Process encoder;Stream stream;StreamWriter log;
    EventList events=new EventList();int frame;bool complete;float lastWindup,lastStrike=-10,lastSlam=-10;int strikes;
    FarmerAnimation actor;Transform bossRig;Transform[] bossArms,iceShards;Quaternion[] armRest;Vector3 actorRest;LineRenderer wave,bladeArc;TrailRenderer swordTrail;
    IEnumerator Start()
    {
        request=JsonUtility.FromJson<Request>(File.ReadAllText(CropHarvestBossCaptureBootstrap.RequestPath));
        Directory.CreateDirectory(request.output);log=new StreamWriter(Path.Combine(request.output,"capture.log")){AutoFlush=true};
        yield return new WaitForSecondsRealtime(4);
        hud=FindFirstObjectByType<FarmHud>();player=hud.player;hud.EnterFarmAfterReload();
        FarmControls.ForceTouch=true;FarmControls.ReleaseAll();Application.runInBackground=true;
        IslandManager.Instance.Travel(1);var world=ExplorationWorld.Instance;
        home=ExplorationWorld.Origin+new Vector3(88.5f,world.SurfaceHeight(88,24)+.15f,24.5f);
        world.EnsureAt(home);player.Teleport(home+new Vector3(-7,.3f,-5));
        yield return new WaitForSecondsRealtime(3);
        boss=FindObjectsByType<CaveBoss>(FindObjectsSortMode.None).OrderBy(b=>Vector3.Distance(b.transform.position,home)).FirstOrDefault();
        if(boss==null)boss=CaveBoss.Create(home,world,player,true);
        AdventureBag.Instance.Slots[6]=new BagSlot{item=106,count=1,durability=100,bonusDamage=12};AdventureBag.Instance.Select(6);
        TimeManager.Instance.Restore(1,.73f,FarmWeather.Sunny);
        hud.interaction.enabled=false;hud.instructions.SetActive(false);if(hud.gameplayChrome!=null)hud.gameplayChrome.SetActive(false);
        foreach(var c in FindObjectsByType<Canvas>(FindObjectsSortMode.None))if(c.renderMode!=RenderMode.WorldSpace)c.enabled=false;
        world.enabled=false; // Director owns framing; prevent the hidden HUD reticle from updating.
        actor=player.visual.GetComponent<FarmerAnimation>();actorRest=player.visual.localPosition;
        if(boss!=null){bossRig=boss.transform.Find("Golem băng • giáp đá khổng lồ");bossArms=boss.GetComponentsInChildren<Transform>().Where(x=>x.name.Contains("khớp vai")).ToArray();}
        if(actor!=null&&actor.arms!=null)armRest=actor.arms.Select(x=>x==null?Quaternion.identity:x.localRotation).ToArray();
        wave=MakeLine("Trailer ice shockwave",new Color(.18f,.8f,1,.8f),.13f,65);bladeArc=MakeLine("Trailer sword arc",new Color(1,.75f,.3f,.9f),.025f,25);
        iceShards=new Transform[12];var iceMaterial=new Material(Shader.Find("Universal Render Pipeline/Lit"));iceMaterial.color=new Color(.3f,.75f,1);iceMaterial.EnableKeyword("_EMISSION");iceMaterial.SetColor("_EmissionColor",new Color(.1f,.4f,.7f));
        for(int i=0;i<iceShards.Length;i++){var shard=GameObject.CreatePrimitive(PrimitiveType.Cube);shard.name="Trailer ice projectile "+i;Destroy(shard.GetComponent<Collider>());shard.GetComponent<Renderer>().sharedMaterial=iceMaterial;iceShards[i]=shard.transform;shard.SetActive(false);}
        if(actor!=null&&actor.toolSocket!=null){var tip=new GameObject("Trailer sword tip").transform;tip.SetParent(actor.toolSocket,false);tip.localPosition=Vector3.up*.85f;swordTrail=tip.gameObject.AddComponent<TrailRenderer>();swordTrail.sharedMaterial=wave.sharedMaterial;swordTrail.time=.16f;swordTrail.startWidth=.14f;swordTrail.endWidth=0;swordTrail.startColor=new Color(1,.75f,.25f,.9f);swordTrail.endColor=new Color(1,.75f,.25f,0);swordTrail.emitting=false;}
        cam=Camera.main;player.cameraRig.enabled=false;var brain=cam.GetComponent("CinemachineBrain") as Behaviour;if(brain!=null)brain.enabled=false;
        cam.nearClipPlane=.05f;cam.farClipPlane=220;cam.fieldOfView=54;
        RenderSettings.fog=true;RenderSettings.fogMode=FogMode.Exponential;RenderSettings.fogColor=new Color(.14f,.17f,.19f);RenderSettings.fogDensity=.011f;
        Time.captureFramerate=24;Application.targetFrameRate=24;
        rt=new RenderTexture(1920,1080,24,RenderTextureFormat.ARGB32);rt.Create();pixels=new Texture2D(1920,1080,TextureFormat.RGB24,false);
        var psi=new System.Diagnostics.ProcessStartInfo(request.ffmpeg,"-y -loglevel error -f rawvideo -pixel_format rgb24 -video_size 1920x1080 -framerate 24 -i pipe:0 -vf vflip -an -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -movflags +faststart \""+Path.Combine(request.output,"boss-live.mp4")+"\"");
        psi.UseShellExecute=false;psi.CreateNoWindow=true;psi.RedirectStandardInput=true;psi.RedirectStandardError=true;
        encoder=System.Diagnostics.Process.Start(psi);stream=encoder.StandardInput.BaseStream;encoder.ErrorDataReceived+=(s,e)=>{if(e.Data!=null)Debug.LogError(e.Data);};encoder.BeginErrorReadLine();
        log.WriteLine("RECORDING source 9eae2bc; boss runtime; unsaved directed demo; 1920x1080 24fps");
        while(frame<1080)
        {
            yield return new WaitForEndOfFrame();player.SetPaused(false);float t=frame/24f;
            if(boss!=null)
            {
                focus=boss.transform.position;
                float angle=.5f+Mathf.Sin(t*.65f)*.8f;float radius=t<7?5.5f:boss.AttackWindup>0?4.4f:2.65f;
                player.Teleport(focus+new Vector3(Mathf.Sin(angle)*radius,.15f,-Mathf.Cos(angle)*radius));
                player.visual.rotation=Quaternion.LookRotation(new Vector3(focus.x-player.transform.position.x,0,focus.z-player.transform.position.z));
                if(t>8&&t<37&&boss.AttackWindup<=0&&player.TryAttack())
                {
                    int before=boss.Health;FarmSwordAim.Strike(boss,player.transform.position);strikes++;lastStrike=t;
                    events.events.Add(new Impact{time=t,kind="strike",health=boss.Health});log.WriteLine("HIT "+t+" health="+boss.Health+" delta="+(before-boss.Health));
                }
                if(lastWindup>0&&boss.AttackWindup<=0){lastSlam=t;events.events.Add(new Impact{time=t,kind="slam",health=boss.Health});}
                lastWindup=boss.AttackWindup;
            }
            if(AdventureWolves.Instance.Health<35)AdventureWolves.Instance.Heal(55);
            Choreograph(t);Direct(t);Capture();frame++;
        }
        stream.Close();encoder.WaitForExit();complete=encoder.ExitCode==0;
        File.WriteAllText(Path.Combine(request.output,"impacts.json"),JsonUtility.ToJson(events,true));
        log.WriteLine("CAPTURE_"+(complete?"OK":"FAILED")+" frames="+frame+" strikes="+strikes+" bossRemaining="+(boss==null?0:boss.Health));log.Close();log=null;
        File.WriteAllText(Path.Combine(request.output,"CAPTURE.md"),"Live Unity 6000.3.22f1, source 9eae2bc. 45s 1080p24. Real surface golem AI and sword Hit damage/cooldown. Directed camera and dodge teleport choreography; demo sword bonusDamage12; health refill when low. Sunset/fog staged for atmosphere. No save called. Effects are cinematic overlays, not shipped gameplay.");
        Time.captureFramerate=0;FarmControls.ReleaseAll();player.SetPaused(true);
    }
    LineRenderer MakeLine(string name,Color color,float width,int count)
    {
        var line=new GameObject(name).AddComponent<LineRenderer>();line.positionCount=count;line.useWorldSpace=true;line.widthMultiplier=width;
        var shader=Shader.Find("Universal Render Pipeline/Particles/Unlit");if(shader==null)shader=Shader.Find("Sprites/Default");
        line.sharedMaterial=new Material(shader);line.sharedMaterial.color=color;line.startColor=color;line.endColor=color;line.enabled=false;return line;
    }
    void Choreograph(float t)
    {
        float progress=(t-lastStrike)/.30f;bool attacking=progress>=0&&progress<1;
        float arc=attacking?Mathf.Sin(progress*Mathf.PI):0;
        bool dodging=boss!=null&&boss.AttackWindup>0;
        float combo=strikes%3;
        player.visual.localPosition=actorRest+Vector3.up*(attacking?.09f*arc:dodging?-.18f:Mathf.Sin(t*8)*.025f);
        player.visual.rotation*=Quaternion.Euler(dodging?18:-10*arc,combo==0?180*arc:combo==1?-30*arc:30*arc,dodging?-16:8*arc);
        if(actor!=null&&actor.arms!=null&&armRest!=null)
        {
            for(int i=0;i<actor.arms.Length;i++)if(actor.arms[i]!=null){actor.arms[i].localRotation=armRest[i];actor.arms[i].rotation=Quaternion.AngleAxis(i==1?-125*arc:-40*arc,player.visual.right)*Quaternion.AngleAxis(i==1?(combo==1?70:-65)*arc:15*arc,player.visual.up)*actor.arms[i].rotation;}
            actor.UpdateSocket();if(swordTrail!=null)swordTrail.emitting=attacking;
        }
        if(actor!=null)foreach(var trail in actor.GetComponentsInChildren<TrailRenderer>())if(trail!=swordTrail)trail.enabled=false;
        bladeArc.enabled=attacking&&arc>.25f;
        if(bladeArc.enabled)for(int i=0;i<25;i++){float a=(-100+i*8+progress*80)*Mathf.Deg2Rad;bladeArc.SetPosition(i,player.transform.position+Vector3.up*1.2f+player.visual.TransformDirection(new Vector3(Mathf.Sin(a)*1.25f,Mathf.Cos(a)*.35f,Mathf.Cos(a)*1.25f)));}
        if(boss!=null&&bossRig!=null)
        {
            float charge=1-Mathf.Clamp01(boss.AttackWindup/boss.AttackWindupDuration);float slam=Mathf.Exp(-Mathf.Max(0,t-lastSlam)*9);
            bossRig.localRotation=Quaternion.Euler(dodging?-14-18*charge:18*slam,Mathf.Sin(t*2)*3,dodging?0:3*Mathf.Sin(t*3));
            bossRig.localPosition=Vector3.up*(dodging?.08f*charge:-.12f*slam);
            foreach(var arm in bossArms)arm.localRotation=Quaternion.Euler(dodging?-95*charge:42*slam,0,arm.localPosition.x>0?-12:12);
        }
        float age=t-lastSlam;wave.enabled=age>=0&&age<.7f;
        if(wave.enabled){float radius=.7f+age*12;wave.widthMultiplier=.14f*(1-age/.7f);for(int i=0;i<65;i++){float a=i*Mathf.PI*2/64;wave.SetPosition(i,focus+new Vector3(Mathf.Sin(a)*radius,.14f+Mathf.Sin(a*8+t*20)*.06f,Mathf.Cos(a)*radius));}}
        for(int i=0;i<iceShards.Length;i++)
        {
            bool show=boss!=null&&(dodging||age>=0&&age<.85f);iceShards[i].gameObject.SetActive(show);if(!show)continue;
            float a=i*Mathf.PI*2/iceShards.Length+t*.25f;float charge=1-Mathf.Clamp01(boss.AttackWindup/boss.AttackWindupDuration);
            float radius=dodging?2.1f:2.1f+age*9;float y=dodging?1.2f+charge*.9f:.45f+Mathf.Sin(age*Mathf.PI)*.8f;
            iceShards[i].position=focus+new Vector3(Mathf.Sin(a)*radius,y,Mathf.Cos(a)*radius);iceShards[i].rotation=Quaternion.Euler(20,t*80+i*30,45);iceShards[i].localScale=new Vector3(.13f,.65f,.13f)*(dodging?.25f+.75f*charge:1-age/.85f);
        }
    }
    void Direct(float t)
    {
        Vector3 target=focus+Vector3.up*2.3f;Vector3 from;float a;
        if(t<4){a=-.5f+t*.15f;from=focus+new Vector3(Mathf.Sin(a)*14,6-t*.65f,-Mathf.Cos(a)*14);}
        else if(t<8){a=.2f+(t-4)*.13f;from=focus+new Vector3(Mathf.Sin(a)*8,1.5f,-Mathf.Cos(a)*8);}
        else{int shot=(int)((t-8)/2.25f)%5;a=shot==0?-.8f:shot==1?.85f:shot==2?2.0f:shot==3?-1.7f:.1f;a+=Mathf.Sin(t*.6f)*.16f;float radius=shot==2?10:shot==4?5.8f:8;float y=shot==2?9:shot==4?2:4;from=focus+new Vector3(Mathf.Sin(a)*radius,y,-Mathf.Cos(a)*radius);}
        if(t>38){from=player.transform.position+new Vector3(-6-(t-38)*.4f,4+(t-38)*.3f,-8);target=player.transform.position+Vector3.up*1.3f;}
        cam.transform.SetPositionAndRotation(from,Quaternion.LookRotation(target-from));
    }
    void Capture()
    {
        var old=cam.targetTexture;var active=RenderTexture.active;cam.targetTexture=rt;cam.Render();RenderTexture.active=rt;
        pixels.ReadPixels(new Rect(0,0,1920,1080),0,0,false);pixels.Apply(false);stream.Write(pixels.GetRawTextureData<byte>().ToArray(),0,1920*1080*3);
        if(frame%120==48)File.WriteAllBytes(Path.Combine(request.output,"qa-"+frame.ToString("D4")+".png"),pixels.EncodeToPNG());
        cam.targetTexture=old;RenderTexture.active=active;
    }
    void OnDestroy(){Time.captureFramerate=0;FarmControls.ReleaseAll();if(!complete){try{stream?.Close();encoder?.WaitForExit(3000);}catch{}log?.WriteLine("INTERRUPTED "+frame);}log?.Dispose();if(rt!=null)rt.Release();}
}
#endif
