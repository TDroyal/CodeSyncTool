### 脚本整体思路
```md
1.代码先同步到gitee

2.在脚本中的commit_id.txt文件写入github上最新一次提交的commit id在左边的例子就应该写入b。

3.启动脚本后，脚本会从下往上去扫描gitee上的new commit，将这些new commit 按序写入commit_list.txt文件中，脚本会自动给每个commit 匹配
一个github用户的token用于后续上传pr。github用户的token在文件user_list.conf中配置。

4.最后脚本会自动的按序将new commit（c->d）cherry pick到github上去形成新的提交。
```
![img.png](img.png)

### 脚本执行
更多细节建议参考代码和上一小节

1.先将github历史最新提交的commit id写入commit_id.txt

2.执行脚本
> python auto.py