#include <algorithm>
#include <cassert>
#include <cstdint>
#include <map>
#include <set>
#include <string>
#include <vector>
struct QByteArray {std::string value;const char *constData() const{return value.c_str();}};
struct QString {
    std::string value;
    QString()=default;QString(const char *v):value(v){}
    bool isEmpty() const{return value.empty();}
    bool operator==(const QString &o) const{return value==o.value;}
    bool operator!=(const QString &o) const{return value!=o.value;}
    bool operator<(const QString &o) const{return value<o.value;}
    QByteArray toUtf8() const{return {value};}
};
struct MAVideoRule {
    bool enabled=true,prepare_source=false;
    QString on_end="hold",start="begin",before="black",reentry="restart",goto_mode="normal";
    int percent=50,delay_ms=0,expected_fade_ms=0,lead_before_end_ms=0;
};
struct MAVideoCue {bool valid=true,reached=false,direct=false;uint64_t event=1;QString target_uuid="scene";float progress=.5f;};
struct MAVideoEntry {QString uuid="source";};
struct MAVideoPending {
    QString source="source";MAVideoRule rule;
    bool fired=true,manual_override=false,restore_hold_after_start=false;
    int64_t resume_ms=-1;uint64_t last_loop_attempt_ms=0,last_preload_attempt_ms=0;
};
enum obs_media_state {OBS_MEDIA_STATE_PLAYING,OBS_MEDIA_STATE_PAUSED,OBS_MEDIA_STATE_STOPPED,OBS_MEDIA_STATE_ENDED};
struct obs_source_t {obs_media_state state=OBS_MEDIA_STATE_PLAYING;int restarts=0,position=42000,refs=1;bool looping=false,ffmpeg=true;};
static obs_source_t media;
static bool control_active=true;
static uint64_t now_ms=2000;
static int live_syncs=0;
bool ma_media_control_active(){return control_active;}
uint64_t GetTickCount64(){return now_ms;}
obs_source_t *obs_get_source_by_uuid(const char *){++media.refs;return &media;}
void obs_source_release(obs_source_t *s){--s->refs;}
bool ma_ffmpeg_source(obs_source_t *s){return s->ffmpeg;}
obs_media_state obs_source_media_get_state(obs_source_t *s){return s->state;}
void obs_source_media_restart(obs_source_t *s){++s->restarts;s->state=OBS_MEDIA_STATE_PLAYING;s->position=0;}
void obs_source_media_play_pause(obs_source_t *s,bool pause){s->state=pause?OBS_MEDIA_STATE_PAUSED:OBS_MEDIA_STATE_PLAYING;}
void obs_source_media_set_time(obs_source_t *s,int64_t time){s->position=int(time);}
void obs_source_show_preloaded_video(obs_source_t *){}
void ma_video_restore_hold(obs_source_t *){}
void ma_video_sync_live_end(obs_source_t *s,const MAVideoRule &rule){assert(control_active);++live_syncs;s->looping=rule.on_end=="loop";}
bool ma_media_automatic_start_allowed(bool fired,bool overridden,bool manual){return !fired&&!overridden&&!manual;}
std::vector<MAVideoEntry> ma_video_sources_in_scene(const QString &){return {{}};}
constexpr int LOG_INFO=0;
void blog(int,const char *,...){}
struct Engine {
    bool suspended=false,enabled=true,got_event=true;
    uint64_t cue_event=1,event_started_ms=0,last_membership_ms=0;
    QString cue_scene="scene";float last_progress=0;MAVideoCue last_cue;
    std::vector<MAVideoPending> pending{MAVideoPending{}},outgoing;
    std::set<QString> continued_sources;
    std::map<QString,int64_t> resume_positions;
    MAVideoRule saved,draft;
    MAVideoRule get_committed(const QString &,const QString &)const{return saved;}
    void release_source(const QString &){}
    void add_pending(const MAVideoCue &,const MAVideoEntry &,const MAVideoRule &,const QString &){assert(false);}
    void enter(const MAVideoCue &,uint64_t){assert(false);}
    void finish_outgoing(const QString &){}
#include "loop_under_test.inc"
};
int main(){
    Engine engine;MAVideoCue cue;
    engine.saved.prepare_source=true;
    engine.tick(cue);assert(!media.looping&&media.restarts==0&&media.position==42000);
    engine.draft=engine.saved;engine.draft.on_end="loop";
    now_ms+=300;engine.tick(cue);assert(!media.looping); // unsaved choice
    engine.saved=engine.draft;engine.last_membership_ms=0;
    engine.tick(cue);assert(media.looping&&media.position==42000&&media.restarts==0);
    assert(engine.pending[0].fired);
    engine.saved.on_end="hold";engine.last_membership_ms=0;
    engine.tick(cue);assert(!media.looping&&media.position==42000&&media.restarts==0);
    for (auto state:{OBS_MEDIA_STATE_PAUSED,OBS_MEDIA_STATE_STOPPED}){
        media.state=state;engine.pending[0].manual_override=true;
        engine.saved.on_end="loop";engine.last_membership_ms=0;engine.tick(cue);
        assert(media.state==state&&media.restarts==0);
    }
    // Collection switch and pilot switch both suppress the actual tick.
    const int before=live_syncs;
    engine.enabled=false;engine.tick(cue);assert(live_syncs==before);
    engine.enabled=true;control_active=false;engine.tick(cue);assert(live_syncs==before);
    control_active=true;engine.suspended=true;engine.tick(cue);assert(live_syncs==before);
    engine.suspended=false;
    // Unprepared/VLC sources repeat only after ENDED, never on a saved edit.
    engine.saved.prepare_source=false;engine.last_membership_ms=0;media.ffmpeg=false;
    media.state=OBS_MEDIA_STATE_PLAYING;engine.tick(cue);assert(media.restarts==0);
    media.state=OBS_MEDIA_STATE_ENDED;now_ms+=1000;engine.tick(cue);assert(media.restarts==1);
    engine.tick(cue);assert(media.restarts==1);
    media.state=OBS_MEDIA_STATE_STOPPED;now_ms+=2000;engine.tick(cue);assert(media.restarts==1);
    assert(media.refs==1);
}
