import triton
import triton.language as tl
import triton.language.extra.tla as tla


@tla.jit
def k_static(arg0):
    with tla.scope.cube():
        v = tla.view(arg0, shape=[16, 32], strides=[64, 1],
                     offsets=[0, 0], space="gm")
        l1 = tla.alloc_buffer([16, 32], tl.float16, space="l1")
        tla.load_gm_to_l1(v, l1)


@tla.jit
def k_dyn(arg0, K):
    with tla.scope.cube():
        v = tla.view(arg0, shape=[16, 32], strides=[K, 1],
                     offsets=[0, 0], space="gm")
        l1 = tla.alloc_buffer([16, 32], tl.float16, space="l1")
        tla.load_gm_to_l1(v, l1)


from triton.language.extra.tla.jit import TLASTSource
target = triton.runtime.driver.active.get_current_target()
for name, fn, sig in [("static", k_static, {"arg0": "*fp16"}),
                      ("dynamic", k_dyn, {"arg0": "*fp16", "arg1": "i32"})]:
    try:
        triton.compile(TLASTSource(fn, sig, constexprs={}), target=target)
        print(name, "OK")
    except Exception as e:
        print(name, "FAIL:", str(e)[:90])
