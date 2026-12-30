#import <Foundation/Foundation.h>
// Independent reference for the standalone synthetic iCloud probe.
#define LEAF_POSITION_PROBE 1
static NSDictionary *positionSnapshot(NSDictionary *r) {
    NSMutableDictionary *out = [NSMutableDictionary dictionaryWithDictionary:@{
        @"version" : @1,
        @"time" : @(NSDate.date.timeIntervalSince1970)
    }];
    for (NSString *k in @[ @"index", @"offset", @"percent", @"anchor" ])
        if (r[k])
            out[k] = r[k];
    return out;
}
static BOOL validPosition(NSDictionary *data) {
    if (![data isKindOfClass:NSDictionary.class])
        return NO;
    for (NSString *k in @[ @"version", @"time", @"index", @"percent", @"offset" ]) {
        id x = data[k];
        if (!x && [k isEqual:@"offset"])
            continue;
        if (![x isKindOfClass:NSNumber.class] || !isfinite([x doubleValue]) || [x doubleValue] < 0)
            return NO;
    }
    if ([data[@"version"] intValue] != 1 || [data[@"percent"] doubleValue] > 100 ||
        [data[@"offset"] doubleValue] > 100 || [data[@"index"] doubleValue] > 1000000)
        return NO;
    NSDictionary *anchor = data[@"anchor"];
    if (anchor) {
        if (![anchor isKindOfClass:NSDictionary.class])
            return NO;
        for (NSString *key in anchor) {
            if (![@[ @"i", @"char", @"f" ] containsObject:key] ||
                ![anchor[key] isKindOfClass:NSNumber.class] || !isfinite([anchor[key] doubleValue]) ||
                [anchor[key] doubleValue] < 0)
                return NO;
        }
        if (![anchor[@"i"] isEqual:data[@"index"]])
            return NO;
    }
    return YES;
}
#import "PositionReference.h"
int main(void){@autoreleasepool{
 NSString *uid=NSUUID.UUID.UUIDString;NSURL *u=positionURL(uid);
 if(!u){puts("iCloud Drive not available");return 2;}
 NSDictionary *d=positionSnapshot(@{@"index":@3,@"percent":@32,@"offset":@25,@"anchor":@{@"i":@3,@"f":@25,@"char":@786},@"title":@"excluded"});
 if(d[@"title"]||!storePosition(u,d)){puts("could not save");return 2;}
 BOOL local=[readPosition(u) isEqual:d],uploaded=NO;NSDate *until=[NSDate dateWithTimeIntervalSinceNow:90];
 int elapsed=0;
 while(until.timeIntervalSinceNow>0){
 [u removeAllCachedResourceValues];NSNumber *sent=nil;
 [u getResourceValue:&sent forKey:NSURLUbiquitousItemIsUploadedKey error:nil];
 if(elapsed++%10==0){
 NSError *err=nil;NSDictionary *metadata=[u resourceValuesForKeys:@[NSURLIsUbiquitousItemKey,NSURLUbiquitousItemIsUploadedKey,NSURLUbiquitousItemIsUploadingKey,NSURLUbiquitousItemUploadingErrorKey,NSURLUbiquitousItemDownloadingStatusKey] error:&err];
 NSLog(@"Cloud metadata %@, error %@",metadata,err?:@"none");
 }
 if(sent.boolValue){uploaded=YES;break;}
 [NSThread sleepForTimeInterval:1];
 }
 printf("Synthetic position round trip: %s, iCloud upload confirmed: %s\n",local?"yes":"no",uploaded?"yes":"no");
 if([readPosition(u) isEqual:d]&&![NSFileManager.defaultManager removeItemAtURL:u error:nil])puts("Test cleanup failed");
 return !(local&&uploaded);
}}
