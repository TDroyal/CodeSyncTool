import time

from git import Repo, GitCommandError
import os
import requests
import json
import string
import random
import shutil
import subprocess

total_commit_number = 0  # 总的commit同步次数

def get_next_commit_id(repo, commit_id):
    author_name = ''         
    next_commit_id = ''
    have_commit = False  # 是否有这次提交
    for commit in repo.iter_commits():  # 按默认顺序（通常是时间倒序，即最新提交在前）遍历仓库的所有提交
        if commit.hexsha == commit_id:  # 哈希
            have_commit = True
            break
        next_commit_id = commit.hexsha  # 下一个commit hash值
    if not have_commit or next_commit_id == '':
        return '', ''
    list_have = []  # commit_id list
    have_author = dict()  # hava_author 没用上
    if os.path.exists('commit_list.txt') == True:   
        with open('commit_list.txt', 'r') as f:
            lines = f.readlines()
            for line in lines:
                line = line.replace('\n','')
                line = line.split('|')
                if len(line) > 0 and line[0] != '\n':
                    list_have.append(line[0])  # commit_id
                if len(line) > 2:  # 第二次执行该脚本：手动添加了作者后
                    have_author[line[0]] = line[2]  # map: {commit_id: author_name}
                if next_commit_id in line:
                    if len(line) > 2:  # 第二次执行该脚本
                        author_name = line[2]
                    break
    if author_name == '':  # 第一次执行该脚本
        unsubmit_commit=[]
        for commit in repo.iter_commits():
            if commit.hexsha not in list_have:  # if list_hava == []
                msg=commit.message
                msg=msg.replace('\n','')
                if len(msg) > 40:
                    msg=msg[0:40]
                msg=commit.hexsha+'|'+msg+'|'
                if have_author.get(commit.hexsha) != None:  # 第二次执行该脚本，手动添加了author_name
                    msg=msg+have_author[commit.hexsha]
                msg=msg+'\n'
                unsubmit_commit.append(msg)
            if commit.hexsha == next_commit_id:
                break
        with open('commit_list.txt', 'a') as f:  # 第一次启动该脚本会创建，后续不会改变该文件了
            f.write(''.join(unsubmit_commit))
    return next_commit_id, author_name

def get_next_commit_id_v1(repo, commit_id):
    author_name = ''
    next_commit_id = ''
    have_commit = False  # 是否有这次提交
    for commit in repo.iter_commits():  # 按默认顺序（通常是时间倒序，即最新提交在前）遍历仓库的所有提交
        if commit.hexsha == commit_id:  # 哈希
            have_commit = True
            break
        next_commit_id = commit.hexsha  # 下一个commit hash值
    if not have_commit or next_commit_id == '':  # commit_id已经是最新的commit信息了，没有commit需要同步了
        return '', ''

    if os.path.exists('commit_list.txt') == True:
        with open('commit_list.txt', 'r') as f:
            lines = f.readlines()
            for line in lines:
                line = line.replace('\n','')
                line = line.split('|')
                if next_commit_id in line:
                    if len(line) > 2:  # 第2-n次执行该函数
                        author_name = line[2]
                    break
    if author_name == '':  # 第一次执行该函数才会走到这里
        unsubmit_commit=[]
        for commit in repo.iter_commits():
            # if commit.hexsha not in list_have:  # if list_hava == []
            msg=commit.message
            msg=msg.replace('\n','')
            if len(msg) > 40:  # 无意义操作
                msg=msg[0:40]
            msg=commit.hexsha+'|'+msg+'|'+'\n'
            unsubmit_commit.append(msg)

            if commit.hexsha == next_commit_id:
                break
        global total_commit_number # 声明使用全局变量
        total_commit_number = len(unsubmit_commit)
        with open('commit_list.txt', 'a') as f:  # 第一次启动该脚本会创建，后续不会改变该文件了
            f.write(''.join(unsubmit_commit))
        print("本次需要同步的commit信息已保存至commit_list.txt中")
    return next_commit_id, author_name
def generate_random_string(length):
    letters =string.ascii_lowercase
    result_str = ''.join(random.choice(letters) for i in range(length))
    return result_str


def fix_author_name(account_mapping):
    # 首先取出user_list_wangchao.conf的username形成一个username列表
    author_list = list(account_mapping.keys())
    # idx = 0
    n = len(author_list)
    # 然后打开commit_list.txt，遍历每一行，在最后增加username即可
    new_lines = []
    with open('commit_list.txt', 'r') as f:
        lines = f.readlines()
        for line in lines:
            line = line.rstrip('\n')
            if line[len(line) - 1] == '|':
                line += author_list[random.randint(0, n - 1)] + '\n'
            else:
                line += '\n'
            # line = line.rstrip('\n') + author_list[idx]
            # idx = (idx + 1) % n
            new_lines.append(line)

    with open('commit_list.txt', 'w') as f:
        f.write(''.join(new_lines))

if __name__ == "__main__":
    total_start = time.time()
    # 如果没有commit_id.txt，则自动创建，并且exit(1)，请往文件中加入上一次往外推送的最后一次的commit_id
    if not os.path.exists('commit_id.txt'):
        with open('commit_id.txt', 'w'):  # 创建空文件
            pass
        print("commit_id.txt 为空, 请往文件中加入上一次往外推送的最后一次的commit_id")
        exit(1)
    else:
        with open('commit_id.txt', 'r') as f:
            line = f.read().strip()
        if line == '':
            print('commit_id.txt 为空, 请往文件中加入上一次往外推送的最后一次的commit_id')
            exit(1)


    # 如果没有commit_list.txt，则自动创建；如果有则清空该file
    if not os.path.exists('commit_list.txt'):
        with open('commit_list.txt', 'w'):  # 创建空文件
            pass
    else:
        with open('commit_list.txt', 'w'):  # 清空文件内容
            pass


    # Gitee 和 GitHub 账户映射
    config_path = os.path.join(os.path.dirname(__file__), 'user_list.conf')
    with open(config_path, 'r') as f:
        config = json.load(f)
    account_mapping = config['account_mapping']
    # 配置变量
    gitee_username = 'openGemini'  # gitee账户名
    gitee_repo = 'openGemini' # gitee仓库名
    total_username= 'openGemini'  # github账户名
    total_repo = 'openGemini' # github仓库名
    # 构建仓库URL
    gitee_repo_url = f"https://gitee.com/{gitee_username}/{gitee_repo}.git" # x = f"https://gitee.com/{gitee_username}/{gitee_repo}.git" # Gitee仓库
    total_github_repo_url = f"git@github.com:{total_username}/{total_repo}.git" # 总仓库 # total_github_repo_url = f"https://github.com/{total_username}/{total_repo}.git" # 总仓库

    local_path = f"/tmp/{gitee_repo}-develop"  # 文件存储路径

    # 执行之前把这个文件删掉
    if os.path.exists(local_path):
        shutil.rmtree(local_path)

    # 克隆Gitee仓库的develop分支到本地
    print("克隆Gitee仓库的develop分支到本地")
    if not os.path.exists(local_path):
        repo = Repo.clone_from(gitee_repo_url, local_path, branch='develop')   # git clone -b develop xxx.git
    else:
        repo = Repo(local_path)
        if repo.head.is_valid():
            repo.git.reset('--hard', 'HEAD') # git reset --hard HEAD 强制将 Git 仓库的当前分支重置到 HEAD 指向的提交，并丢弃所有未提交的更改（包括工作区修改和暂存区的变更）
        repo.git.fetch('origin', 'develop')  # git fetch origin develop 从远程仓库（origin）拉取 develop 分支的最新提交记录到本地仓库，但不会自动合并或修改本地工作区的文件。
        repo.git.checkout('develop')         # git checkout develop   切换分支到develop
    repo.git.gc()
    
    # 添加总仓库作为新的远程仓库total
    if "total" not in repo.remotes:
        total_remote = repo.create_remote("total", total_github_repo_url)
    else:
        total_remote = repo.remotes["total"]
        total_remote.set_url(total_github_repo_url)
    # 拉取GitHub的total分支
    print("拉取总仓库的最新代码")
    if "total_head" in repo.heads:   # 获取所有本地分支的列表
        repo.delete_head("total_head", force=True)  # 删除已存在的本地 total_head 分支   git branch -D total_head  # 强制删除本地分支
    #     repo.git.checkout("total_head")
    #     repo.git.pull("total", "main")
    # else:
    # 如果本地没有total_head分支，先fetch远程分支信息
    print(repo.git.config("--list"))
    try:
        # total_remote.fetch(refspec="main:refs/remotes/total/main", force=True)  # git fetch total main:refs/remotes/total/main --force   从远程仓库 total 拉取 main 分支信息
        # total_remote.fetch(refspec="main:refs/remotes/total/main", force=True)
        subprocess.run(["git", "fetch", "total", "main:refs/remotes/total/main", "--force"],
                  cwd=local_path, check=True, timeout=60*60)   # 一小时超时  16:22-17:00  大约40分支
    except subprocess.TimeoutExpired:
        print("Fetch操作超时")
        exit(1)
    except subprocess.CalledProcessError as e:
        print(f"Git命令执行失败: {e}")
        exit(1)
    # except Exception as e:
    #     print(f"操作失败: {e}")
    #     exit(1)

    repo.create_head("total_head", f"refs/remotes/total/main")     #  git branch total_head total/main  # 基于远程分支创建本地分支
    print("拉取总仓库的最新代码完成")
    repo.git.checkout("develop")

    #下面应该循环开始做了是吧
    cnt = 0
    while True:
        turn_start = time.time()
        # 读取commit_id.txt，得到应该从哪个commit开始同步  (从这个commit_id的下一个commit开始推送)
        gitee_commit_id = ''
        with open('commit_id.txt', 'r') as f:
            gitee_commit_id = f.read().strip()
        if gitee_commit_id == '':
            print('commit_id.txt is empty')
            exit(1)
        next_commit_id, gitee_user_name = get_next_commit_id_v1(repo, gitee_commit_id)

        if next_commit_id == '':  # 说明没有最新的commit需要同步到github上去（没有东西需要往外推）
            print(f'{gitee_commit_id}已经是最后一个commit了，完美结束')
            print(f'本次同步代码总耗时为：{round(time.time() - total_start)} s')
            exit(0)

        if cnt > 0:
            print(f"开始提交第{cnt}次pr, commit_hash: {next_commit_id}")

        if gitee_user_name == '':  # 第一次执行该脚本，到这里就结束了，主要获取需要往外推的commit list  然后让我们手动补充一列author_name
            fix_author_name(account_mapping)
            print("用户信息已在commit_list.txt中自动补充完成")
            cnt += 1
            continue

        # 获取commit信息
        commit = repo.commit(next_commit_id)
        commit_msg = commit.message
        match_id_idx = commit_msg.find('Match-id')
        if match_id_idx != -1:
            commit_msg = commit_msg[0:match_id_idx].rstrip()

        # 从映射中获取需要提交的commit对应的GitHub账户信息
        github_account = account_mapping.get(gitee_user_name)
        print(f"commit author name is {gitee_user_name}")
        if not github_account:
            print(f"未找到 Gitee 用户 {gitee_user_name} 的 GitHub 账户映射。")
            exit(1)

        github_username = github_account['username']
        github_email = github_account['email']
        github_token = github_account['token']
        github_repo_url = f"https://github.com/{github_username}/{gitee_repo}.git"    # 某个用户的openGemini.git仓库
        print(f"将 Gitee 仓库 {gitee_repo} 中的提交 {next_commit_id} 同步到 GitHub 仓库 {github_repo_url}。")
        # print(f"将 Gitee 仓库 {gitee_repo} 中的提交 {gitee_commit_id} 同步到 GitHub 仓库 {github_repo_url}。")

        # 配置GitHub账户信息
        repo.git.config('user.name', github_username)
        repo.git.config('user.email', github_email)

        # 添加个人GitHub作为新的远程仓库，并使用token进行认证
        if github_username not in repo.remotes:
            github_url=github_repo_url.replace('https://', f'https://{github_username}:{github_token}@')
            print(f"add remote {github_url}")
            github_remote = repo.create_remote(github_username, github_url)
        else:
            github_remote = repo.remotes[github_username]
            github_url=github_repo_url.replace('https://', f'https://{github_username}:{github_token}@')
            print(f"set remote url {github_url}")
            github_remote.set_url(github_url)

        # 拉取个人GitHub的main分支，并更新个人仓库
        print(f"拉取GitHub：{github_repo_url}的main_copy分支")
        if 'main_copy' in repo.heads:
            repo.delete_head('main_copy', force=True)
        repo.create_head('main_copy', 'total_head')
        repo.git.checkout('main_copy')
        #随机创建远程个人仓库
        rep_name = 'main_copy_'+generate_random_string(10)
        # 更新个人仓库
        repo.git.push(github_username, f'main_copy:{rep_name}')
        print(f"成功将创建远程分支：{rep_name}")
        # 将Gitee的特定提交cherry-pick到当前分支
        try:
            repo.git.cherry_pick(next_commit_id,no_commit=True)
            current_commit = repo.head.commit
            new_commit_msg = commit_msg
            repo.git.commit('-m', new_commit_msg,'-s')
            print(f"成功将commit_id: {next_commit_id} commit到本地的main_copy分支")
        except GitCommandError as e:
            print(f"Cherry-pick失败: {e}")
            msg = str(e)
            if 'nothing to commit' in msg:
                print('\ncherry-pick is empty, skip')
            else:
                exit(1)

        # 推送到GitHub的main_copy分支
        try:
            github_remote.push(refspec=f'main_copy:refs/heads/{rep_name}', force=True)
            print(f"已将 Gitee 仓库 {gitee_repo} 中的提交 {next_commit_id} 推送到 GitHub 的 {rep_name} 分支。")
            # print(f"已将 Gitee 仓库 {gitee_repo} 中的提交 {gitee_commit_id} 推送到 GitHub 的 {rep_name} 分支。")
        except GitCommandError as e:
            print(f"推送到GitHub失败: {e}")
            exit(0)

        # 创建GitHub PR
        # 使用的GitHub token缺少repo: status或repo_deployment权限
        # 创建具有足够权限的token
        # 需要的权限范围：
        # - repo (完全控制仓库)
        # - repo:status (获取提交状态)
        # - repo_deployment (部署权限)

        headers = {'Authorization': f'token {github_token}'}
        data = {
            'title': commit_msg,
            'head': f'{github_username}:{rep_name}',  # 源分支
            'base': 'main',  # 目标分支
            'body': commit_msg,  # PR描述
            'maintainer_can_modify': True,  # 允许维护者修改PR
        }
        response = requests.post(f'https://api.github.com/repos/{total_username}/{total_repo}/pulls', json=data, auth=(github_username, github_token))
        if response.status_code == 201:
            print(f"已创建 GitHub PR: {response.json()['html_url']}")
        else:
            print(f"创建 GitHub PR失败: {response.json()}")
            if 'A pull request already exists' in response.text:
                print('PR已存在')
            else:
                exit(1)

        spent_time = round(time.time() - turn_start)
        print(f"[{next_commit_id}:第{cnt}次pr由{gitee_user_name}提交成功!!!本次pr提交耗时为：{spent_time} s, "
              f"预估脚本剩余执行时间为：{spent_time * (total_commit_number - cnt)} s]")
        cnt += 1
        with open('commit_id.txt', 'w') as f:
            f.write(next_commit_id)
