#include <ignition/gazebo/System.hh>
#include <ignition/gazebo/components/Name.hh>
#include <ignition/gazebo/components/Model.hh>
#include <ignition/gazebo/components/Pose.hh>
#include <ignition/plugin/Register.hh>
#include <fstream>
#include <iomanip>
using namespace ignition::gazebo;
struct Recorder: System, ISystemPostUpdate {
 std::ofstream f; long next=0; Entity e[3]={};
 void PostUpdate(const UpdateInfo &u,const EntityComponentManager &m) override{
 if(u.paused)return;
 long ns=std::chrono::duration_cast<std::chrono::nanoseconds>(u.simTime).count();
 if(ns<next)return;
 if(!f.is_open()){f.open(getenv("POSEFILE"));f<<"stamp,min_separation";for(int i=1;i<=3;i++)for(auto v:{"x","y","yaw"})f<<",car"<<i<<"_"<<v;f<<std::endl<<std::setprecision(15);}
 ignition::math::Pose3d p[3]; double gap=1e6;
 for(int i=0;i<3;i++){
 if(!e[i])e[i]=m.EntityByComponents(components::Model(),components::Name("car"+std::to_string(i+1)));
 auto a=m.Component<components::Pose>(e[i]);if(!a)return;p[i]=a->Data();
 for(int j=0;j<i;j++)gap=std::min(gap,hypot(p[i].X()-p[j].X(),p[i].Y()-p[j].Y()));}
 f<<ns*1e-9<<","<<gap;for(auto &q:p)f<<","<<q.X()<<","<<q.Y()<<","<<q.Yaw();f<<std::endl;
 next=ns+1000000000L/atoi(getenv("POSEHZ"));
 }};
IGNITION_ADD_PLUGIN(Recorder,System,ISystemPostUpdate)