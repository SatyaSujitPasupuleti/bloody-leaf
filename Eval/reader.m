// Test-only probe. The release package does not link this file.
#import <AppKit/AppKit.h>
#import <WebKit/WebKit.h>
#import <objc/runtime.h>

@protocol ReaderActions
- (void)send:(NSString *)name data:(id)payload;
@end

static NSUserDefaults *store;
static NSString *suite;
uintptr_t test_defaults(void) {
    if (!store) {
        suite = NSUUID.UUID.UUIDString;
        store = [[NSUserDefaults alloc] initWithSuiteName:suite];
    }
    return (uintptr_t)(__bridge void *)store;
}
static void check(BOOL ok, NSString *name) {
    if (!ok) {
        NSLog(@"FAIL %@",name);
        [store removePersistentDomainForName:suite];
        exit(1);
    }
}

void probe_reader(uintptr_t raw) {
    id<ReaderActions> owner = (__bridge id)(void *)raw;
    NSDictionary *model = objc_getAssociatedObject(owner,sel_registerName("leafModel"));
    [NSTimer scheduledTimerWithTimeInterval:.05 repeats:YES block:^(NSTimer *timer) {
        if (![model[@"frontendReady"] boolValue]) return;
        [timer invalidate];
        WebView *view = model[@"web"];
        DOMDocument *doc = model[@"document"];
        check(!view.preferences.javaScriptEnabled && !view.window.visible,@"hidden and scripts disabled");
        NSMutableString *html = [@"<html><body><script>bad</script><h1>Chapter</h1>" mutableCopy];
        for (int i=0;i<80;i++)
            [html appendString:@"<p class='center' style='margin-top:2px'>Test 🔖 paragraph for the reader with enough words to wrap across lines.</p>"];
        [html appendString:@"</body></html>"];
        NSDictionary *chapter = @{@"html":html,@"css":@".center {font-weight:bold; padding-left:120px}",
            @"i":@0,@"count":@2,@"names":@[@"Chapter",@"Next"],@"files":@[@"one",@"two"],
            @"record":@{@"title":@"Test"}};
        [owner send:@"chapter" data:chapter];
        DOMElement *article = [doc getElementById:@"text"];
        check([model[@"pageCount"] intValue]>2 && [model[@"columns"] intValue]==1,@"single-page layout");
        check(![article querySelector:@"script"] && [article querySelectorAll:@"p"].length==80,@"markup filtering");
        NSString *style = [[article querySelector:@"p"] getAttribute:@"style"];
        check([style containsString:@"bold"] && [style containsString:@"center"] &&
              ![style containsString:@"120px"],@"publisher styles");
        [owner send:@"dragPage" data:@[@"start",@1,@0.42,@0.1,@0]];
        BOOL reduced = NSWorkspace.sharedWorkspace.accessibilityDisplayShouldReduceMotion;
        check(reduced || [[model[@"front"] getAttribute:@"style"] containsString:@"polygon"],@"fold path");
        [owner send:@"dragPage" data:@[@"cancel",@1,@0.42,@0,@0]];
        check([model[@"position"] intValue]==0,@"cancel");
        [owner send:@"dragPage" data:@[@"start",@1,@0.6,@0.1,@1]];
        [owner send:@"dragPage" data:@[@"end",@1,@0.7,@0.1,@1]];
        check([model[@"position"] intValue]==1 && [model[@"lastAnchor"][@"char"] intValue]>0,@"turn and anchor");
        [(DOMHTMLElement *)[doc getElementById:@"bookmark"] click];
        check([model[@"marks"] count]==1,@"bookmark");
        [owner send:@"dragPage" data:@[@"start",@1,@0.2,@0,@0]];
        [owner send:@"dragPage" data:@[@"move",@-1,@0.5,@0,@1]];
        [owner send:@"dragPage" data:@[@"end",@-1,@0.7,@0.1,@1]];
        check([model[@"position"] intValue]==0,@"reversal");
        [(DOMHTMLElement *)[doc getElementById:@"find"] click];
        DOMHTMLInputElement *input = model[@"queryInput"];
        input.value = @"paragraph";
        DOMEvent *event = [doc createEvent:@"Event"];
        [event initEvent:@"input" canBubbleArg:YES cancelableArg:NO];
        [input dispatchEvent:event];
        NSNumber *ticket = model[@"searchId"];
        check(ticket.intValue>0,@"search ticket");
        NSRange match = [article.textContent rangeOfString:@"paragraph"];
        NSDictionary *hit = @{@"i":@0,@"char":@(match.location),@"term":@"paragraph",@"preview":@"Test paragraph"};
        [owner send:@"results" data:@{@"id":@0,@"hits":@[hit]}];
        check(![doc querySelector:@"#results button"],@"ignore stale results");
        [owner send:@"results" data:@{@"id":ticket,@"hits":@[hit]}];
        DOMHTMLElement *result = (id)[doc querySelector:@"#results button"];
        check(result!=nil,@"current search results");
        [result click];
        check([view.selectedDOMRange.toString isEqual:@"paragraph"],@"UTF-16 search highlight");
        [owner send:@"dragPage" data:@[@"start",@1,@0.45,@0,@0]];
        [owner send:@"dragPage" data:@[@"cancel",@1,@0.45,@0,@0]];
        [(DOMHTMLElement *)[doc getElementById:@"appearance"] click];
        DOMNodeList *options = [doc querySelectorAll:@"#popup button"];
        for (int i=0;i<options.length;i++) {
            DOMHTMLElement *button = (id)[options item:i];
            if ([button.textContent isEqual:@"Two pages"]) { [button click]; break; }
        }
        check([model[@"columns"] intValue]==2,@"two-page layout");
        [(DOMHTMLElement *)[doc getElementById:@"next"] click];
        check([model[@"position"] intValue]==2,@"spread advance");
        dispatch_after(dispatch_time(DISPATCH_TIME_NOW,700*NSEC_PER_MSEC),dispatch_get_main_queue(),^{
            check(!model[@"stage"] && !model[@"foldTimer"],@"fold cleanup");
            NSMutableDictionary *last = [chapter mutableCopy];
            last[@"record"] = @{@"title":@"Test",@"anchor":@{@"i":@0,@"end":@1}};
            [owner send:@"chapter" data:last];
            NSDictionary *anchor = model[@"lastAnchor"];
            [owner send:@"dragPage" data:@[@"start",@1,@0.4,@0,@0]];
            if (!reduced) {
                [owner send:@"chapterPreview" data:@{@"token":model[@"previewSerial"],@"html":@"<html><body><p>Preview text</p></body></html>"}];
                check([[model[@"incoming"] textContent] containsString:@"Preview text"],@"chapter preview");
                check([model[@"lastAnchor"] isEqual:anchor],@"preview preserves location");
            }
            [owner send:@"dragPage" data:@[@"cancel",@1,@0.4,@0,@0]];
            [(DOMHTMLElement *)[doc getElementById:@"appearance"] click];
            [(DOMHTMLElement *)[doc querySelector:@"[data-action=curl]"] click];
            [(DOMHTMLElement *)[doc getElementById:@"previous"] click];
            check(!model[@"stage"],@"disabled animation");
            [(DOMHTMLElement *)[doc querySelector:@"[data-action=back]"] click];
            check(view.hidden && !model[@"textMap"],@"reader teardown");
            [store removePersistentDomainForName:suite];
            puts("PASS Blood reader layout, typography, gestures, bookmarks, spreads and cleanup");
            exit(0);
        });
    }];
}
