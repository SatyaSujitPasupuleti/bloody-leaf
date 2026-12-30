#import <AppKit/AppKit.h>
#import <libproc.h>
#import <dlfcn.h>
#import <mach/mach_time.h>
static double now(void){return NSProcessInfo.processInfo.systemUptime;}
static void pump(double t){[NSRunLoop.currentRunLoop runUntilDate:[NSDate dateWithTimeIntervalSinceNow:t]];}
static BOOL stats(pid_t pid,struct rusage_info_v4 *r){
 return proc_pid_rusage(pid,RUSAGE_INFO_V4,(rusage_info_t *)r)==0;
}
static int sample(NSURL *url){
 NSWorkspaceOpenConfiguration *cfg=[NSWorkspaceOpenConfiguration configuration];
 cfg.createsNewApplicationInstance=YES;cfg.activates=NO;cfg.hides=YES;cfg.promptsUserIfNeeded=NO;
 NSString *token=NSUUID.UUID.UUIDString;
 BOOL leaf=[url.lastPathComponent isEqual:@"Leaf.app"];
 NSString *fixture=NSProcessInfo.processInfo.environment[@"LEAF_FIXTURE"];
 if(leaf){
 NSMutableDictionary *env=[@{@"LEAF_EVAL":@"1",@"LEAF_TRACE":token} mutableCopy];
 if([NSProcessInfo.processInfo.environment[@"LEAF_HOVER"] boolValue])env[@"LEAF_HOVER"]=@"1";
 if(fixture)env[@"LEAF_FIXTURE"]=fixture;
 if([NSProcessInfo.processInfo.environment[@"LEAF_COLD"] boolValue])env[@"LEAF_COLD"]=@"1";
 cfg.environment=env;
 }
 NSWorkspace *workspace=NSWorkspace.sharedWorkspace;
 NSArray *old=[workspace.runningApplications valueForKey:@"processIdentifier"];
 __block NSRunningApplication *app=nil;__block NSError *failure=nil;
 double begin=now();
 [workspace openApplicationAtURL:url configuration:cfg completionHandler:^(NSRunningApplication *a,NSError *err){app=a;failure=err;}];
 while(!failure&&(!app||!app.finishedLaunching)&&now()-begin<15)pump(.005);
 double ms=(now()-begin)*1000;
 if(!app||[old containsObject:@(app.processIdentifier)]||![app.bundleURL.path.stringByResolvingSymlinksInPath isEqual:url.path.stringByResolvingSymlinksInPath]){
 fprintf(stderr,"No separate instance of %s: %s\n",url.lastPathComponent.UTF8String,failure.localizedDescription.UTF8String?:"unexpected launch");return 2;
 }
 pid_t pid=app.processIdentifier;
 BOOL ready=app.finishedLaunching;
 double end=now()+3;
 while(now()<end&&!app.terminated)pump(.02);
 struct rusage_info_v4 r={0};
 BOOL valid=ready&&!app.terminated&&stats(pid,&r);
 if(valid){
 mach_timebase_info_data_t timebase;mach_timebase_info(&timebase);
 double cpu=(r.ri_user_time+r.ri_system_time)*(double)timebase.numer/timebase.denom/1e6;
 double mb=1048576.;
 NSMutableDictionary *out=[@{@"app":url.lastPathComponent.stringByDeletingPathExtension,@"launch_ms":@(ms),@"main_mib":@(r.ri_phys_footprint/mb),@"peak_main_mib":@(r.ri_lifetime_max_phys_footprint/mb),@"main_cpu_ms":@(cpu),@"main_rss_mib":@(r.ri_resident_size/mb)} mutableCopy];
 // Optional helper attribution. Exclude helpers whose responsible process cannot be established.
 pid_t (*owner)(pid_t)=dlsym(RTLD_DEFAULT,"responsibility_get_pid_responsible_for_pid");
 if(owner){
 pid_t list[16384];int n=proc_listallpids(list,sizeof list);double related=0;int found=0,missing=0;
 for(int j=0;j<MIN(n,16384);j++){
 pid_t p=list[j];if(p<=1||p==pid||owner(p)!=pid)continue;
 struct rusage_info_v4 helper={0};if(!stats(p,&helper)){missing++;continue;}
 related+=helper.ri_phys_footprint/mb;found++;
 }
 out[@"helpers"]=@(found);out[@"unreadable"]=@(missing);out[@"attributed_mib"]=@(related+r.ri_phys_footprint/mb);
 }
 NSString *path=[NSTemporaryDirectory() stringByAppendingPathComponent:token];
 NSDictionary *trace=[NSDictionary dictionaryWithContentsOfFile:path];
 if(trace){
   NSMutableDictionary *relative=[NSMutableDictionary dictionary];
   for(NSString *key in trace) {
     if ([key hasPrefix:@"startup_"]) out[key]=trace[key];
     else relative[key]=@([trace[key] doubleValue]-begin*1000);
   }
   out[@"timeline_ms"]=relative;out[@"shelf_ms"]=relative[@"shelf"];
   [[NSFileManager defaultManager] removeItemAtPath:path error:nil];
 }
 if(leaf&&fixture){
 NSString *openPath=[path stringByAppendingString:@".open"];
 double deadline=now()+12;
 while(![[NSFileManager defaultManager] fileExistsAtPath:openPath]&&!app.terminated&&now()<deadline)pump(.02);
 NSDictionary *book=[NSDictionary dictionaryWithContentsOfFile:openPath];
 if(book){[out addEntriesFromDictionary:book];[[NSFileManager defaultManager] removeItemAtPath:openPath error:nil];}
 }
 NSData *data=[NSJSONSerialization dataWithJSONObject:out options:0 error:nil];
 fwrite(data.bytes,1,data.length,stdout);puts("");fflush(stdout);
 }else fprintf(stderr,"Process exited early or metrics unavailable for %s\n",url.lastPathComponent.UTF8String);
 if(!app.terminated)[app terminate];
 double timeout=now()+2;while(!app.terminated&&now()<timeout)pump(.05);
 if(!app.terminated&&!app.active&&valid){
 // Only a background process created here, with the same kernel start time.
 struct rusage_info_v4 check={0};
 if(stats(pid,&check)&&check.ri_proc_start_abstime==r.ri_proc_start_abstime&&check.ri_proc_start_abstime>0){
 fprintf(stderr,"Requesting SIGTERM for background test PID %d after graceful quit timeout.\n",pid);
 kill(pid,SIGTERM);timeout=now()+3;while(!app.terminated&&now()<timeout)pump(.05);
 }
 }
 if(!app.terminated){fprintf(stderr,"Benchmark instance did not quit. No forced termination.\n");return 3;}
 return valid?0:2;
}
int main(int argc,char **argv){@autoreleasepool{
 if(argc!=2)return 1;
 NSURL *url=[NSURL fileURLWithPath:@(argv[1]) isDirectory:YES];
#ifdef LEAF_STARTUP_CONTROL
 if(![@[@"Control.app",@"Leaf.app"] containsObject:url.lastPathComponent])return 1;
#else
 if(![@[@"Books.app",@"Leaf.app"] containsObject:url.lastPathComponent])return 1;
#endif
 return sample(url);
}}
