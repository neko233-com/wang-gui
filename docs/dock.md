# 多窗口停靠

一棵 [Dock 树](../src/dock.wang) 管理一组可互相拖放的窗口。每个非空窗口有一个根，分支保存两个子区和分隔比例，叶子保存一组页签。应用持有面板内容、原生窗口和输入会话，树只管理归属、顺序与几何。

在应用中用 `import gui;` 和 `gui.dock_create`、`gui.dock_move` 等带前缀的入口。下文使用独立模块的短名，示例的相对路径以本库 `tests/` 为基准。

## 从页签拆出侧栏

```wang
import "../src/dock.wang" as d;
@Version("1")

@Test
fn workspace(){
    const t=d.create();
    Assert(d.add(t,10,1));
    Assert(d.add(t,10,2));
    Assert(d.add(t,10,3));
    Assert(d.move(t,1,2,"left",false));
    const split=t.nodes.Get(d.index(t,d.root(t,10)));
    split.ratio=2500;
    Assert(d.layout(t,10,806,480));
    AssertEq(t.nodes.Get(d.index(t,d.group(t,1))).w,200);
    const before=d.save(t);
    Assert(d.detach(t,2,20,true));
    AssertEq(d.owner(t,3),20);
    Assert(d.move(t,3,1,"center",true));
    AssertEq(d.root(t,20),0);
    Assert(d.layout(t,10,806,480));
    AssertEq(t.nodes.Get(d.index(t,d.root(t,10))).tabs.Len(),3);
    Assert(d.restore(t,before));
    Assert(d.layout(t,10,806,480));
    AssertEq(t.nodes.Get(d.index(t,d.group(t,1))).w,200);
}
```

窗口与面板各用一套稳定的正 `int64` ID。面板在整棵树中唯一。`root(t,window)`、`group(t,panel)` 返回节点句柄，`owner(t,panel)` 返回窗口 ID，找不到均返回 0。节点槽位会复用，跨结构变更只保留业务 ID。使用 `const i=d.index(t,id)` 检查句柄，失效时返回 -1。仅在 `i>=0` 时用 `t.nodes.Get(i)` 读取节点。

| 操作 | 结果 |
| --- | --- |
| `add(t,window,panel)` | 空窗建根，已有根时沿 first 找到首组。新页签追加到末尾并激活。 |
| `select(t,panel)`、`reorder(t,panel,index)` | 激活或移到组内从 0 开始的最终位置。重排保留当前激活页。 |
| `move(t,panel,targetPanel,zone,whole)` | 用目标组的任一面板定位。center 追加到组末尾，left、right、top、bottom 在该边创建等分子区。 |
| `detach(t,panel,newWindow,whole)` | 移入指定空窗。调用方创建和定位原生窗口。 |
| `remove(t,panel)` | 移除页签。移走最后一页时，兄弟子树自动提升，空窗口失去根。 |

`whole=true` 搬走整个页签组，保留顺序与激活页。向自身移动整组会失败。组内有多页时可以单独拆出当前页。无效 ID、未知落区、越界位置、向非空窗口分离等操作返回 false，保持原有结构。关闭浮窗前逐组移动到主窗的目标页。主窗为空时先用 `detach` 接回第一组。

## 布局、命中与拖动

1. 每次改变结构、比例或窗口大小后，对受影响的非空窗口分别调用 `layout(t,window,w,h)`。坐标从各自客户区左上角开始，单位为像素，矩形不含右边与下边。遍历 `t.nodes` 时仅处理 `n.window==window` 的节点，跳过已释放的窗口 ID 0。
2. `n.axis==""` 表示叶子，在 `n.x/y/w/h` 绘制 `n.tabs` 和 `n.active` 对应的内容。分支的 `axis` 为 x（左右）或 y（上下），子节点为 `first/second`。分隔条矩形为 `sx/sy/sw/sh`。
3. `hit(t,window,x,y)` 返回命中的叶子或分隔条句柄，`splitter` 只返回分隔条。拖动时用 `resize(t,splitId,x,y)` 传入期望的分隔条中心，成功后已重排。按下时保存中心与鼠标的偏差和旧比例，取消时恢复比例并重排。
4. 拖动页签时用目标窗客户区坐标调用 `probe(t,window,x,y)`。成功后 `t.target` 为目标面板，`t.zone` 为落区，`t.x/y/w/h` 为当前目标内的预览。四边各取四分之一，角落按相对距离选择最近边。分隔条和界外返回 false 并清空预览。预览依据移动前的目标矩形，源组消失时最终尺寸以重排为准。
5. 使用原生会话时参见 [多窗口示例](../examples/docking.wang)。源窗口执行 `gui.drag_start`、`gui.drag_update`。每个有效样点按目标窗口调用 `gui.drag_over`，释放时重新判定落区再提交 `gui.drag_drop`。取消或关闭端点时调用 `gui.drag_cancel`。窗口创建或移动失败时需将已分离的组接回。

默认 `t.minW=80`、`t.minH=60`、`t.gap=6`，均可调。尺寸范围为 0 到 10⁹ 像素。分支 `ratio` 为首子区占扣除分隔条后长度的万分比，范围 1 至 9999。布局迭代计算子树最小尺寸，窗口过小时按两侧最低需求分摊剩余空间，允许零宽高，保留比例以便放大后恢复。没有可调整的空间时 `resize` 返回 false。

## 保存、恢复与撤销

在一次编辑开始前保存 `before=d.save(t)`。编辑成功后将非空的 before 压入撤销栈。撤销时先保存当前状态，再调用 `d.restore(t,before)`，成功后才把先前的当前状态推入重做栈。连续拖动分隔条只需在按下时记录一次。

`WGD1` 使用十进制整数和换行，按每个非空窗口的先序写入。下例的左栏宽度占可分配空间的四分之一，右栏第 3 页处于激活状态。

```text
WGD1 80 60 6
W 10
x 2500
L 1 1
L 3 2 3
```

首行记录最小宽、高和分隔条厚度。`W` 后是窗口 ID。`x` 或 `y` 后是比例，每个分支恰有两个子树。`L` 后先写激活面板 ID，再按序列出该组全部面板 ID。只有首行表示空树。输出采用 LF，也接受 CRLF。

恢复先在独立候选树中验证版本、数字范围、窗口和面板唯一性、分支完整性及激活页归属。失败保留原树、几何与预览。成功后旧节点句柄全部失效，须重新布局。快照不含窗口位置、面板内容、系统句柄与拖动状态。应用应先结束拖动，按恢复的 ID 关联业务数据及原生窗口。若需要限制允许打开的面板，先恢复到临时树并核对业务 ID。

[逻辑回归](../tests/dock.test.wang) 覆盖嵌套、回接、空组折叠、边界命中、预览与失败保护。真实窗口捕获、跨屏坐标和 GPU 呈现需单独验证。
