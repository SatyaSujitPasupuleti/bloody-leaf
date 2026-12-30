// Leaf-only position backups. Never edit the Books container or its databases.
#import <CommonCrypto/CommonDigest.h>
static NSURL *positionURL(NSString *identity) {
    NSString *base =
        [NSHomeDirectory() stringByAppendingPathComponent:@"Library/Mobile Documents/com~apple~CloudDocs"];
    if (![NSFileManager.defaultManager fileExistsAtPath:base])
        return nil;
    NSData *data = [identity dataUsingEncoding:NSUTF8StringEncoding];
    unsigned char bytes[CC_SHA256_DIGEST_LENGTH];
    CC_SHA256(data.bytes, (CC_LONG)data.length, bytes);
    NSMutableString *name = [NSMutableString string];
    for (int i = 0; i < CC_SHA256_DIGEST_LENGTH; i++)
        [name appendFormat:@"%02x", bytes[i]];
    return
        [NSURL fileURLWithPath:[[base stringByAppendingPathComponent:@"Leaf/Positions"]
                                   stringByAppendingPathComponent:[name stringByAppendingString:@".plist"]]];
}
#ifndef LEAF_POSITION_PROBE
extern void leaf_snapshot(uintptr_t source, uintptr_t destination, double now);
extern int64_t leaf_valid_position(uintptr_t data);
static NSDictionary *positionSnapshot(NSDictionary *r) {
    NSMutableDictionary *out = [NSMutableDictionary dictionary];
    leaf_snapshot((uintptr_t)(__bridge void *)r, (uintptr_t)(__bridge void *)out,
                  NSDate.date.timeIntervalSince1970);
    return out;
}
static BOOL validPosition(NSDictionary *data) {
    return leaf_valid_position((uintptr_t)(__bridge void *)data) != 0;
}
#endif
static BOOL storePosition(NSURL *url, NSDictionary *data) {
    if (!url || !validPosition(data))
        return NO;
    if (![NSFileManager.defaultManager createDirectoryAtURL:url.URLByDeletingLastPathComponent
                                withIntermediateDirectories:YES
                                                 attributes:nil
                                                      error:nil])
        return NO;
    NSFileCoordinator *coordinator = [[NSFileCoordinator alloc] initWithFilePresenter:nil];
    __block BOOL saved = NO;
    [coordinator coordinateWritingItemAtURL:url
                                    options:NSFileCoordinatorWritingForReplacing
                                      error:nil
                                 byAccessor:^(NSURL *u) {
                                     NSDictionary *previous = [NSDictionary dictionaryWithContentsOfURL:u];
                                     if (validPosition(previous) &&
                                         [previous[@"time"] doubleValue] > [data[@"time"] doubleValue])
                                         return;
                                     saved = [data writeToURL:u atomically:YES];
                                 }];
    return saved;
}
static NSDictionary *readPosition(NSURL *url) {
    if (!url)
        return nil;
    NSString *state = nil;
    [url getResourceValue:&state forKey:NSURLUbiquitousItemDownloadingStatusKey error:nil];
    if ([state isEqual:NSURLUbiquitousItemDownloadingStatusNotDownloaded]) {
        [NSFileManager.defaultManager startDownloadingUbiquitousItemAtURL:url error:nil];
        return nil;
    }
    __block NSDictionary *result = nil;
    [[[NSFileCoordinator alloc] initWithFilePresenter:nil]
        coordinateReadingItemAtURL:url
                           options:0
                             error:nil
                        byAccessor:^(NSURL *u) {
                            NSDictionary *data = [NSDictionary dictionaryWithContentsOfURL:u];
                            if (validPosition(data))
                                result = data;
                        }];
    return result;
}
