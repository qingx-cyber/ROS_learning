from setuptools import find_packages, setup

package_name = 'piper_pick_place'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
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

    # Executable nodes
    entry_points={
        'console_scripts': [
            'task_manager = piper_pick_place.task_manager:main',
            'arm_executor = piper_pick_place.arm_executor:main',
            'test_step1 = piper_pick_place.test_step1:main',
            'main_task = piper_pick_place.main_task:main',
            'move_to_pose = piper_pick_place.move_to_pose:main',
            'test_pose = piper_pick_place.test_pose:main',
            'test_gripper = piper_pick_place.test_gripper:main',
            'test_grasp_friction = piper_pick_place.test_grasp_friction:main',
        ],
    },
)
