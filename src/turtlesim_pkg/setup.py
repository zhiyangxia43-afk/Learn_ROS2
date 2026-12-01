from setuptools import find_packages, setup

package_name = 'turtlesim_pkg'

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
    maintainer='xia',
    maintainer_email='zhiyangxia43@gmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'turtlsim_ctrl_node = turtlesim_pkg.turtlsim_ctrl_node:main',
            'turtle_gui_ctrl_node = turtlesim_pkg.turtle_gui_ctrl_node:main',
        ],
    },
)
