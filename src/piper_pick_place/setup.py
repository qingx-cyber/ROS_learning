from setuptools import find_packages, setup

package_name = 'piper_pick_place'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),# 自动查找 Python package， 并在 colcon build 时安装到 install/ 下
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='besteve',
    maintainer_email='besteve@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },

    #可执行节点
    entry_points={
        'console_scripts': [
            'task_manager = piper_pick_place.task_manager:main', #注册,ros2 run piper_pick_place task_manager会执行：piper_pick_place/task_manager.py 里面的：main()
            'arm_executor = piper_pick_place.arm_executor:main',
            'test_step1 = piper_pick_place.test_step1:main',
            'main_task = piper_pick_place.main_task:main',
        ],
    },
)
