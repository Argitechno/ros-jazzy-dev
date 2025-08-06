import json
import os
import shlex

def build_docker_run_cmd(devcontainer_path, image_name, user_uid_gid):
    with open(devcontainer_path, 'r') as f:
        config = json.load(f)

    run_args = config.get('runArgs', [])
    mounts = config.get('mounts', [])
    container_env = config.get('containerEnv', {})
    workspace_mount = config.get('workspaceMount', None)
    workspace_folder = config.get('workspaceFolder', None)

    cmd_parts = ['docker run -it']

    # === Apply runArgs (with env substitution) ===
    skip_next = False
    runarg_env_keys = set()
    for i, arg in enumerate(run_args):
        if skip_next:
            skip_next = False
            continue

        if arg in ('-e', '--env'):
            if i + 1 < len(run_args):
                env_assignment = run_args[i + 1]
                key = env_assignment.split('=')[0]
                runarg_env_keys.add(key)

                # Substitute ${env:VAR}
                while '${env:' in env_assignment:
                    start = env_assignment.find('${env:')
                    end = env_assignment.find('}', start)
                    if end == -1:
                        break
                    var_name = env_assignment[start+6:end]
                    val = os.environ.get(var_name, '')
                    val_escaped = shlex.quote(val)
                    env_assignment = env_assignment[:start] + val_escaped + env_assignment[end+1:]

                cmd_parts.append(f'-e {env_assignment}')
                skip_next = True
            else:
                cmd_parts.append(arg)
        else:
            cmd_parts.append(arg)

    # === Add containerEnv as -e (skip already in runArgs) ===
    for key, val in container_env.items():
        if key in runarg_env_keys:
            continue
        val_escaped = shlex.quote(val)
        cmd_parts.append(f'-e {key}={val_escaped}')

    # === Handle workspaceMount ===
    if workspace_mount:
        parts = workspace_mount.split(',')
        source = None
        target = None
        options = []
        for p in parts:
            k, v = p.split('=', 1)
            if k == 'source':
                if v == '${localWorkspaceFolder}':
                    v = os.path.abspath(os.path.join(os.getcwd(), ".."))
                source = v
            elif k == 'target':
                target = v
            else:
                options.append(v)
        if source and target:
            options = [opt for opt in options if opt != 'bind']
            mount_str = f'-v {source}:{target}'
            if options:
                mount_str += f':{":".join(options)}'
            cmd_parts.append(mount_str)

    # === Handle additional mounts ===
    for mount in mounts:
        parts = mount.split(',')
        source = None
        target = None
        options = []
        for p in parts:
            k, v = p.split('=', 1)
            if k == 'source':
                source = v
            elif k == 'target':
                target = v
            else:
                options.append(v)
        if source and target:
            options = [opt for opt in options if opt != 'bind']
            mount_str = f'-v {source}:{target}'
            if options:
                mount_str += f':{":".join(options)}'
            cmd_parts.append(mount_str)

    # === Add user ===
    if user_uid_gid:
        cmd_parts.append(f'--user {user_uid_gid}')

    # === Set working directory ===
    if workspace_folder:
        cmd_parts.append(f'-w {workspace_folder}')

    # === Image and shell ===
    cmd_parts.append(image_name)
    cmd_parts.append('/bin/bash')

    return ' '.join(cmd_parts)

if __name__ == "__main__":
    devcontainer_path = 'devcontainer.json'
    image_name = 'post_two'
    user_uid_gid = '1000:1000'

    docker_cmd = build_docker_run_cmd(devcontainer_path, image_name, user_uid_gid)
    print(docker_cmd)
