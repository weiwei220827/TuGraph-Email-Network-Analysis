# TuGraph部署步骤

本机 docker 是兼容脚本，未提供守护进程。按官方 v4.5.2 指南使用 DEB，普通用户解包至工作区。来源 https://github.com/TuGraph-family/tugraph-db/blob/v4.5.2/docs/zh-CN/source/1.guide.md 。以下首次初始化用于全新目录，已部署实例直接用最后一行启动，先确认本实例已经停止。
    
    curl -fL https://tugraph-web.oss-cn-beijing.aliyuncs.com/tugraph/tugraph-4.5.2/tugraph-4.5.2-1.x86_64.deb -o official.deb
    apt download libgfortran4
    dpkg-deb -x official.deb runtime
    dpkg-deb -x libgfortran4*deb runtime
    export T="$PWD/runtime/usr/local"
    export PATH="$T/bin:$PATH" LD_LIBRARY_PATH="$T/lib64/lgraph:$PWD/runtime/usr/lib/x86_64-linux-gnu"
    taskset -c 4-7 lgraph_import -d ./db -g email_network -c 03*/import.json
    nohup bash 03*/start.sh >service.log 2>&1 </dev/null &

服务仅监听 http://127.0.0.1:17070 ，采用随包 resource 前端。RPC 和 Bolt 关闭。首次启动后通过本机 REST 修改管理员密码。凭据存于工作目录权限 0600 的 .secret，未打包。配置文件含工作目录绝对路径。
