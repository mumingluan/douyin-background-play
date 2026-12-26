# 抖音后台播放

LSPosed 模块，处理“当前作品暂不支持退出后继续播放”。需要在抖音里自行开启后台播放，模块沿用抖音的播放器、后台服务和媒体通知。

## 工作方式

在 `Aweme.getStatus()` 返回时，将内存中 `listen_video_status` 的限制值 `1` 改为 `0`。按 Gson 的 `SerializedName` 注解查找字段，不依赖混淆后的字段名。其他状态值保持原样。

模块只作用于抖音主进程，没有轮询、常驻服务或联网权限。停用模块并重新启动抖音即可恢复。不会修改抖音 APK 或手机系统分区。

## 安装

安装 APK，在 LSPosed 启用并选择抖音，然后重新启动抖音。无需重启手机。

## 兼容性

目前分析和验证对象是抖音 40.7.0（400701）。字段缺失、类型变化、匹配歧义或接口变化时不启用补丁。不能保证所有后续版本兼容。

这里只解除这一项作品标记限制，直播、付费内容和其他播放条件仍由抖音处理。

## 构建

安装 JDK 21、Android SDK platform 36 和 build-tools 37.0.0，设置 `JAVA_HOME`、`ANDROID_HOME` 后运行 `python build.py`。使用本机 `~/.android/debug.keystore` 的 `androiddebugkey` 签名，不随项目提供密钥。产物在 `dist/`。

作者：Axuan。许可证：MIT。
