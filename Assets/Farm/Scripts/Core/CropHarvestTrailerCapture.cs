#if UNITY_EDITOR
using System;
using System.Collections;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using NongTrai;

// Editor-only filmmaking tool. Opt-in request file; never saves gameplay or scene.
[InitializeOnLoad]
public static class CropHarvestTrailerCaptureBootstrap
{
    static CropHarvestTrailerCaptureBootstrap()
    {
        EditorApplication.playModeStateChanged += state =>
        {
            if(state == PlayModeStateChange.EnteredPlayMode && File.Exists(RequestPath))
                EditorApplication.delayCall += () => new GameObject("Crop Harvest trailer director").AddComponent<CropHarvestTrailerCapture>();
        };
    }
    public static string RequestPath => Path.GetFullPath(Path.Combine(Application.dataPath,"../Temp/crop-harvest-capture.json"));
}

public sealed class CropHarvestTrailerCapture : MonoBehaviour
{
    [Serializable] public class Request { public string ffmpeg; public string output; }
    Request request; new Camera camera; FarmHud hud; FarmPlayer player; FieldManager field;
    FarmPlot plot; FarmAnimal animal; Camera selected; RenderTexture rt; Texture2D pixels;
    System.Diagnostics.Process encoder; Stream stream; StreamWriter log;
    int frame; int previousShot=-1; bool complete; Vector3 miniCenter; GameObject mini;
    static readonly float[] ends={4,9,13,16,21,27,30,33,37,40,45};
    readonly string[] names={"farm-crane","crop-actions","animals","fishing-pond","restaurant","voxel-exploration","runner","number-game","miniature","hero","closing"};
    IEnumerator Start()
    {
        request=JsonUtility.FromJson<Request>(File.ReadAllText(CropHarvestTrailerCaptureBootstrap.RequestPath));
        Directory.CreateDirectory(request.output);log=new StreamWriter(Path.Combine(request.output,"capture.log")){AutoFlush=true};
        log.WriteLine("Source main a13f41f; live Unity runtime; directed camera; crop growth accelerated; no save commands.");
        yield return new WaitForSecondsRealtime(4);
        hud=FindFirstObjectByType<FarmHud>();player=hud.player;field=hud.interaction.field;
        hud.EnterFarmAfterReload(); hud.instructions.SetActive(false); if(hud.gameplayChrome!=null)hud.gameplayChrome.SetActive(false);
        TimeManager.Instance.Restore(1,.43f,FarmWeather.Sunny);
        hud.interaction.enabled=false;
        camera=Camera.main; player.cameraRig.enabled=false;
        var brain=camera.GetComponent("CinemachineBrain") as Behaviour;if(brain!=null)brain.enabled=false;
        camera.fieldOfView=52;camera.nearClipPlane=.05f;camera.farClipPlane=350;
        Application.runInBackground=true; Time.captureFramerate=24; Application.targetFrameRate=24;
        FarmControls.ForceTouch=true; FarmControls.ReleaseAll();
        plot=FindObjectsByType<FarmPlot>(FindObjectsSortMode.None).OrderBy(x=>x.id).First();
        animal=FindObjectsByType<FarmAnimal>(FindObjectsSortMode.None).FirstOrDefault(x=>x.species==AnimalSpecies.Cow)??FindFirstObjectByType<FarmAnimal>();
        var allPlots=FindObjectsByType<FarmPlot>(FindObjectsSortMode.None).OrderBy(x=>x.id).ToArray();
        for(int i=0;i<Math.Min(16,allPlots.Length);i++) allPlots[i].Restore(PlotState.Ready,field.crops[i%Math.Min(3,field.crops.Length)],1,1);
        plot.Restore(PlotState.Untilled,null,0,0);
        foreach(var c in FindObjectsByType<Canvas>(FindObjectsSortMode.None))if(c.renderMode!=RenderMode.WorldSpace)c.enabled=false;
        rt=new RenderTexture(1920,1080,24,RenderTextureFormat.ARGB32);rt.Create();pixels=new Texture2D(1920,1080,TextureFormat.RGB24,false);
        var psi=new System.Diagnostics.ProcessStartInfo(request.ffmpeg,"-y -loglevel error -f rawvideo -pixel_format rgb24 -video_size 1920x1080 -framerate 24 -i pipe:0 -vf vflip -an -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -movflags +faststart \""+Path.Combine(request.output,"gameplay-live.mp4")+"\"");
        psi.UseShellExecute=false;psi.CreateNoWindow=true;psi.RedirectStandardInput=true;psi.RedirectStandardError=true;
        encoder=System.Diagnostics.Process.Start(psi);stream=encoder.StandardInput.BaseStream;
        encoder.ErrorDataReceived+=(s,e)=>{if(e.Data!=null)Debug.LogError("Trailer encoder: "+e.Data);};encoder.BeginErrorReadLine();
        log.WriteLine("RECORDING 1920x1080 24fps frames=1080");
        while(frame<1080)
        {
            yield return new WaitForEndOfFrame();
            float t=frame/24f;int shot=Array.FindIndex(ends,x=>t<x);float start=shot==0?0:ends[shot-1];float u=(t-start)/(ends[shot]-start);
            if(shot!=previousShot){EnterShot(shot);previousShot=shot;log.WriteLine("SHOT "+shot+" "+names[shot]+" frame="+frame);}
            DirectShot(shot,u); CaptureFrame();frame++;
        }
        stream.Close();encoder.WaitForExit();complete=encoder.ExitCode==0;
        log.WriteLine(complete?"CAPTURE_OK frames=1080 duration=45":"CAPTURE_FAILED exit="+encoder.ExitCode);log.Flush();
        Time.captureFramerate=0;FarmControls.ReleaseAll();player.SetPaused(true);
        if(complete){File.WriteAllText(Path.Combine(request.output,"CAPTURE.md"),"# Live gameplay capture\n\nUnity Editor 6000.3.22f1; source main a13f41f. 1920×1080, 24 fps, 45 seconds. Recorded directly from the running game camera. Camera paths directed for trailer; crops seeded and growth fast-forwarded in this unsaved demo session. Runner and number minigame run using real game systems. Miniature is PC model, not mobile AR tracking. No gameplay/scene save called.\n\n"+string.Join("\n",names.Select((n,i)=>"- "+n+" "+(i==0?0:ends[i-1])+"–"+ends[i]+"s")));}
        log.Close();log=null;
    }
    void EnterShot(int s)
    {
        FarmControls.ReleaseAll();selected=camera;camera.enabled=true;camera.cullingMask=~0;
        if(s==1){player.Teleport(plot.transform.position+new Vector3(0,.4f,-1.8f));player.visual.rotation=Quaternion.identity;}
        if(s==2){player.Teleport(animal.transform.position+new Vector3(-2,.4f,-2));animal.Feed(hud.interaction.shop,out _);}
        if(s==3){var pier=FindFirstObjectByType<FishingPier>();if(pier!=null)player.Teleport(pier.transform.position+Vector3.up*.4f);}
        if(s==4){var r=FarmRestaurant.Ensure();if(!r.State.open)r.ToggleOpen();player.Teleport(RestaurantWorld.Center+new Vector3(7,.4f,15));}
        if(s==5){IslandManager.Instance.Travel(1);player.cameraRig.enabled=false;}
        if(s==6){FarmRunner.Instance.Restore(new RunnerState{tickets=3});FarmRunner.Instance.StartRun();selected=FarmRunner.Instance.RunCamera;}
        if(s==7){FarmRunner.Instance.Finish();hud.Resume();IslandManager.Instance.Travel(0);FarmNumberMemory.Instance.Open();foreach(var c in FindObjectsByType<Canvas>(FindObjectsSortMode.None))if(c.renderMode!=RenderMode.WorldSpace)c.enabled=true;}
        if(s==8){FarmNumberMemory.Instance.Close();foreach(var c in FindObjectsByType<Canvas>(FindObjectsSortMode.None))if(c.renderMode!=RenderMode.WorldSpace)c.enabled=false;mini=new GameObject("Trailer miniature");miniCenter=new Vector3(0,2000,0);mini.transform.position=miniCenter;FarmAR.BuildMiniature(mini.transform);camera.cullingMask=1<<30;camera.nearClipPlane=.01f;camera.farClipPlane=5;camera.fieldOfView=48;}
        if(s==9||s==10){camera.nearClipPlane=.05f;camera.farClipPlane=350;camera.fieldOfView=52;hud.Resume();player.Teleport(IslandManager.FarmArrival);TimeManager.Instance.Restore(1,.43f,FarmWeather.Sunny);}
    }
    void DirectShot(int s,float u)
    {
        if(s==0)Move(new Vector3(-32+u*14,29-u*10,-27+u*9),new Vector3(0,0,9));
        if(s==1){var p=plot.transform.position;Move(p+new Vector3(-4+u*2,2.4f,-4),p+Vector3.up*.6f);if(Math.Abs(u-.08f)<.005f){plot.Work(field.Current,out _);player.TriggerAnimation("Hoe");}if(Math.Abs(u-.24f)<.005f){plot.Work(field.Current,out _);player.TriggerAnimation("Hoe");}if(u>.3f&&u<.75f)plot.Tick(field.Current.growthSeconds/54f);if(u>.75f&&plot.State==PlotState.Ready){plot.Work(field.Current,out var count);field.Record(field.Current,count);player.TriggerAnimation("Attack");}}
        if(s==2){var p=animal.transform.position;float a=(u*.5f+.6f)*Mathf.PI;Move(p+new Vector3(Mathf.Sin(a)*5,2.6f,Mathf.Cos(a)*5),p+Vector3.up*.8f);}
        if(s==3){var p=FindFirstObjectByType<FishingPier>().transform.position;Move(p+new Vector3(-7+u*5,4.5f,-8),p+new Vector3(1,0,-3));}
        if(s==4){var p=RestaurantWorld.Center;if(u<.55f)Move(p+new Vector3(-32+u*18,12-u*7,38-u*13),p+new Vector3(0,6,0));else Move(p+new Vector3(-5+(u-.55f)*8,2.6f,5),p+new Vector3(7,1.4f,-8));}
        if(s==5){var p=player.transform.position;Move(p+new Vector3(-9+u*10,5+u*8,-12),p+new Vector3(0,1,7));if(u>.1f&&u<.9f){FarmControls.Move=Vector2.up;if(frame%16==0)player.TriggerAnimation("Attack");}else FarmControls.Move=Vector2.zero;}
        if(s==6){selected=FarmRunner.Instance.RunCamera;int lane=FarmRunner.Instance.ClearLaneAhead;FarmRunner.Instance.ChangeLane(lane-FarmRunner.Instance.Lane);if(frame%35==0)FarmRunner.Instance.Jump();}
        if(s==7){Move(new Vector3(-15,12,-9),new Vector3(0,0,9));if(frame%18==0&&FarmNumberMemory.Instance.Game!=null&&!FarmNumberMemory.Instance.Game.Finished){var g=FarmNumberMemory.Instance.Game;g.Cells[Array.IndexOf(g.Values,g.Target)].onClick.Invoke();}}
        if(s==8){float a=(u*.55f+.15f)*Mathf.PI;Move(miniCenter+new Vector3(Mathf.Sin(a)*.85f,.65f,Mathf.Cos(a)*.85f),miniCenter);}
        if(s==9)Move(player.transform.position+new Vector3(-4+u*2,2.7f,-5),player.transform.position+Vector3.up*1.1f);
        if(s==10)Move(new Vector3(25+u*5,19+u*5,-24-u*7),new Vector3(0,0,6));
    }
    void Move(Vector3 from,Vector3 to){camera.transform.SetPositionAndRotation(from,Quaternion.LookRotation(to-from));}
    void CaptureFrame()
    {
        var cam=selected??camera;var old=cam.targetTexture;var active=RenderTexture.active;
        var canvasList=FindObjectsByType<Canvas>(FindObjectsSortMode.None).Where(c=>c.enabled&&c.renderMode==RenderMode.ScreenSpaceOverlay).ToArray();
        foreach(var c in canvasList){c.renderMode=RenderMode.ScreenSpaceCamera;c.worldCamera=cam;c.planeDistance=cam.nearClipPlane+.1f;}
        Canvas.ForceUpdateCanvases();cam.targetTexture=rt;cam.Render();RenderTexture.active=rt;pixels.ReadPixels(new Rect(0,0,1920,1080),0,0,false);pixels.Apply(false);
        var data=pixels.GetRawTextureData<byte>().ToArray();stream.Write(data,0,data.Length);
        if(frame%120==48)File.WriteAllBytes(Path.Combine(request.output,"qa-"+frame.ToString("D4")+".png"),pixels.EncodeToPNG());
        cam.targetTexture=old;RenderTexture.active=active;foreach(var c in canvasList){c.renderMode=RenderMode.ScreenSpaceOverlay;c.worldCamera=null;}
    }
    void OnDestroy(){Time.captureFramerate=0;FarmControls.ReleaseAll();if(!complete){try{stream?.Close();encoder?.WaitForExit(3000);}catch{}log?.WriteLine("CAPTURE_INTERRUPTED frame="+frame);}log?.Dispose();if(rt!=null)rt.Release();}
}
#endif
