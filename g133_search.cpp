#include <bits/stdc++.h>
using namespace std;
using A=array<int,32>; using H=array<uint16_t,16>;
struct Eval{int gain,c,a,u; H h; array<int,16> l;};
int bp(int x){int s=x/32,v=x%32;return (1-s)*32+(v/4)*4+(v%2)*2+(v%4)/2;}
bool eval(const A& q,Eval& e){int t[64],sp[64];fill(t,t+64,-1);fill(sp,sp+64,-1);uint16_t h[16]={}; int len[16]={};
 for(int s=0;s<2;s++){for(int j=0;j<16;j++){int v=q[s*16+j],x=(1-s)*32+2*q[(1-s)*16+v/2]+v%2;int ev=j<8?j:8+s*4+(j-8)/2;t[x]=ev;h[ev]|=1<<(v/2);}
 for(int j=8;j<16;j+=2)for(int i=0;i<2;i++){int x=s*32+2*q[s*16+j]+i,y=s*32+2*q[s*16+j+1]+(s==0?1-i:i);sp[x]=y;sp[y]=x;}}
 uint64_t seen=0;int entries=0; for(int x=0;x<64;x++)if(t[x]>=0&&!(seen>>x&1)){int ev=t[x],y=bp(x),l=0;h[ev]|=1<<((x%32)/4);while(t[y]<0){int z=sp[y];if(z<0)abort();int s=y/32,v=(y%32)/2,j=8;while(q[s*16+j]!=v)++j;h[ev]|=(1<<(8+s*4+(j-8)/2))|(1<<((y%32)/4))|(1<<((z%32)/4));y=bp(z);++l;}if(t[y]!=ev)return false;h[ev]|=1<<((y%32)/4);seen|=(1ull<<x)|(1ull<<y);len[ev]=l;if(ev<8&&l)entries|=1<<ev;}
 if(__builtin_popcount((unsigned)entries)!=2)return false;
 H g;copy(h,h+16,g.begin());for(int k=0;k<16;k++)for(int j=0;j<16;j++)if(g[j]>>k&1)g[j]|=g[k];
 int ca=0,cc=0;for(int j=0;j<8;j++){if(g[j]&0xff00)cc++;ca|=g[j]&0xff00;}
 int gain=0;int r[2],z=0;for(int i=0;i<8;i++)if(entries>>i&1)r[z++]=i;
 int k[2]={g[r[0]]&0xff00,g[r[1]]&0xff00},b[2]={};for(int j=0;j<8;j++)for(int i=0;i<2;i++)if(j==r[i]||(g[j]>>r[i]&1))b[i]|=1<<j; // full reach may traverse A: cut formula use full ancestors per creation instead
 // Exact maximum Hall deficiency over all positive subsets, only 256 subsets for accepted candidates.
 int dp[256]={};for(int m=1;m<256;m++){int j=__builtin_ctz((unsigned)m);dp[m]=dp[m&(m-1)]|(g[j]&0xff00);gain=max(gain,2*(__builtin_popcount((unsigned)m)-__builtin_popcount((unsigned)dp[m])));}
 e={gain,cc,__builtin_popcount((unsigned)ca),2,{}, {}};copy(h,h+16,e.h.begin());copy(len,len+16,e.l.begin());return true;}
struct Hash{size_t operator()(const A&a)const{size_t h=0;for(int x:a)h=h*131+x+1;return h;}};
int main(int argc,char**argv){int limit=argc>1?atoi(argv[1]):100;vector<A> seeds;A x;while(cin>>x[0]){for(int i=1;i<32;i++)cin>>x[i];seeds.push_back(x);}unordered_set<A,Hash> all,expanded;set<H> graphs;vector<pair<A,Eval>> pool;long long tested=0,valid=0;mt19937 rng(133001);auto add=[&](const A&q){tested++;Eval e;if(!eval(q,e))return;valid++;if(!all.insert(q).second)return;if(graphs.insert(e.h).second){pool.emplace_back(q,e);cout<<e.gain<<' '<<e.c<<' '<<e.a;for(int v:q)cout<<' '<<v;cout<<'\n';}};for(auto&q:seeds)add(q);vector<pair<int,int>> moves;for(int s=0;s<2;s++)for(int i=0;i<16;i++)for(int j=i+1;j<16;j++)moves.emplace_back(s*16+i,s*16+j);for(int step=0;step<limit;step++){vector<int> inds;for(int i=0;i<(int)pool.size();i++)if(!expanded.count(pool[i].first))inds.push_back(i);if(inds.empty())break;shuffle(inds.begin(),inds.end(),rng);int mode=step%4;auto score=[&](int i){auto e=pool[i].second;return mode==0?make_tuple(e.gain,-e.a,-e.c):mode==1?make_tuple(-e.a,e.gain,-e.c):mode==2?make_tuple(-e.c,-e.a,e.gain):make_tuple(e.gain,-e.c,-e.a);};stable_sort(inds.begin(),inds.end(),[&](int i,int j){return score(i)<score(j);});A q=pool[inds[0]].first;expanded.insert(q);for(int i=0;i<(int)moves.size();i++){auto[a,b]=moves[i];swap(q[a],q[b]);add(q);for(int j=i+1;j<(int)moves.size();j++){auto[c,d]=moves[j];swap(q[c],q[d]);add(q);swap(q[c],q[d]);}swap(q[a],q[b]);}if(step%10==9)cerr<<step+1<<" tested "<<tested<<" valid "<<valid<<" graphs "<<graphs.size()<<" assignments "<<all.size()<<endl;}
cerr<<"FINAL "<<tested<<' '<<valid<<' '<<all.size()<<' '<<graphs.size()<<' '<<expanded.size()<<endl;}
